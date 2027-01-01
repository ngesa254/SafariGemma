const $ = s => document.querySelector(s);
const ns = 'http://www.w3.org/2000/svg';
const ornament = $('#ornament'), wave = $('#wave');
for (let i=0;i<12;i++) {
  const p=document.createElementNS(ns,'path');
  for(const [k,v] of Object.entries({d:'M48 11L60 23L72 11',transform:'rotate('+i*30+' 60 60)',fill:'none',stroke:'#ceb68d','stroke-width':4}))p.setAttribute(k,v);
  ornament.append(p);
}
for(let i=0;i<80;i++){
  const h=4+Math.abs(Math.sin(i*1.4)*Math.sin(Math.PI*i/80))*45,r=document.createElementNS(ns,'rect');
  for(const [k,v] of Object.entries({x:i*4+1,y:(55-h)/2,width:2,height:h,rx:1,fill:i%7===0?'#c67c55':'#c9d8c0'}))r.setAttribute(k,v);
  wave.append(r);
}
const mic=$('#mic'), file=$('#file'), player=$('#player'), label=$('#recordLabel'), status=$('#status');
const transcribe=$('#transcribe'), cancel=$('#cancel'), progress=$('#progress'), output=$('#transcript'), copy=$('#copy'), exportBtn=$('#export');
const picker=$('#model'), modelNote=$('#modelNote'), modelStatus=$('#modelStatus');
let worker=null, recorder=null, stream=null, clip=null, audioURL=null, timer=null, busy=false, requesting=false, transcript='';

/* ---------- model versions (../models.json: the one file edited to publish a new version) ---------- */
let registry=null, current=null;
const HF=(repo,rev,file)=>`https://huggingface.co/${repo}/resolve/${rev}/${encodeURIComponent(file)}`;
function specOf(m){
  return {model:{id:m.id,url:HF(m.hf_repo,m.revision,m.model_file),sha256:m.model_sha256,bytes:m.model_bytes,language:m.language_slot},
          vad:{url:HF(m.hf_repo,m.revision,m.vad_file),sha256:m.vad_sha256,bytes:m.vad_bytes}};
}
function showModel(m){
  current=m;
  $('#statParams').textContent=(m.parameters/1e6).toFixed(2)+'M';
  $('#statQuant').textContent=m.quantization;
  $('#statSize').textContent=(m.model_bytes/1e6).toFixed(2)+' MB';
  modelStatus.textContent=m.status;
  modelNote.textContent=m.summary;
  $('#versionName').textContent=m.name;
  const card=$('#cardLink'); card.href=`https://huggingface.co/${m.hf_repo}`;
}
async function loadRegistry(){
  try{
    const r=await fetch('../models.json',{cache:'no-cache'});
    if(!r.ok)throw new Error('HTTP '+r.status);
    registry=await r.json();
  }catch(e){say('Could not load the model list ('+e.message+').');picker.disabled=true;return}
  picker.replaceChildren();
  for(const m of registry.models){
    const o=document.createElement('option');o.value=m.id;o.textContent=`${m.id} · ${m.name}`;picker.append(o);
  }
  let saved=null;try{saved=localStorage.getItem('safarinjema-model')}catch{}
  const want=registry.models.find(m=>m.id===saved)||registry.models.find(m=>m.id===registry.default)||registry.models[0];
  picker.value=want.id;showModel(want);controls();
}
picker.onchange=()=>{
  const m=registry?.models.find(x=>x.id===picker.value);if(!m)return;
  showModel(m);try{localStorage.setItem('safarinjema-model',m.id)}catch{}
  clearResult();say(`Version ${m.id} selected. It downloads the first time you transcribe, then stays on this device.`);
};

function say(s){status.textContent=s}
function controls(){
  const rec=recorder?.state==='recording';
  mic.disabled=busy||requesting;
  file.disabled=busy||requesting||rec;
  picker.disabled=busy||!registry;
  transcribe.disabled=busy||requesting||rec||!clip||!current;
  cancel.hidden=!busy;
  copy.disabled=exportBtn.disabled=busy||!transcript;
}
function clearResult(){transcript='';output.textContent='Your Kiswahili transcript will appear here.';controls()}
function preview(blob){
  if(audioURL)URL.revokeObjectURL(audioURL);
  clip=blob;audioURL=URL.createObjectURL(blob);player.src=audioURL;player.hidden=false;
  clearResult();say('Audio ready. Select Transcribe in Kiswahili.');controls();
}
function resetRecording(){
  clearTimeout(timer);stream?.getTracks().forEach(t=>t.stop());stream=null;
  mic.classList.remove('recording');label.textContent='Record your voice';mic.setAttribute('aria-label','Record your voice');controls();
}
mic.addEventListener('click',async()=>{
  if(busy||requesting)return;
  if(recorder?.state==='recording'){recorder.stop();return}
  if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder){say('Microphone unavailable. Open on HTTPS or localhost, or upload an audio file.');return;}
  requesting=true;controls();
  try{
    stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1}});
    const chunks=[];
    recorder=new MediaRecorder(stream);
    recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)};
    recorder.onstop=()=>{if(chunks.length)preview(new Blob(chunks,{type:recorder.mimeType}));resetRecording()};
    recorder.onerror=()=>{say('Recording failed. Try uploading audio.');resetRecording()};
    recorder.start();
    mic.classList.add('recording');label.textContent='Stop recording';mic.setAttribute('aria-label','Stop recording');
    say('Recording locally. Press the microphone to stop. Maximum 10 minutes.');
    timer=setTimeout(()=>{if(recorder?.state==='recording')recorder.stop()},600000);
  }catch(err){say('Microphone access denied or unavailable. '+err.message);resetRecording()}
  finally{requesting=false;controls()}
});
file.onchange=e=>{
  const chosen=e.target.files?.[0];e.target.value='';
  if(!chosen)return;
  if(chosen.size>100*1024*1024){say('Choose a file smaller than 100 MB.');return}
  preview(chosen);
};
async function decode16k(blob){
  const ctx=new AudioContext();
  try{
    const decoded=await ctx.decodeAudioData(await blob.arrayBuffer());
    if(decoded.duration>600)throw new Error('Maximum duration is 10 minutes.');
    const frames=Math.ceil(decoded.duration*16000);
    if(!frames)throw new Error('The audio file is empty.');
    const offline=new OfflineAudioContext(1,frames,16000);
    const source=offline.createBufferSource();source.buffer=decoded;source.connect(offline.destination);source.start();
    const rendered=await offline.startRendering();
    return new Float32Array(rendered.getChannelData(0));
  }finally{await ctx.close()}
}
function stopBusy(){busy=false;progress.hidden=true;controls()}
function discardWorker(){worker?.terminate();worker=null}
function ensureWorker(){
  if(worker)return worker;
  worker=new Worker('./asr-worker.js');
  worker.onmessage=({data:m})=>{
    if(m.type==='status')say(m.text);
    else if(m.type==='progress')progress.value=m.value;
    else if(m.type==='partial')output.textContent=m.text||'Listening for speech…';
    else if(m.type==='result'){
      transcript=m.text;
      output.textContent=transcript||'No speech recognized.';
      const speed=m.elapsed?m.seconds/m.elapsed:0;
      say('Finished locally with '+m.model+' in '+m.elapsed.toFixed(1)+' s'+(speed?' · '+speed.toFixed(1)+'× real time':'')+'. Experimental output: please review.');
      stopBusy();
    }else if(m.type==='error'){output.textContent='No transcript generated.';say(m.text);discardWorker();stopBusy()}
  };
  worker.onerror=e=>{say('Inference worker failed: '+e.message);discardWorker();stopBusy()};
  return worker;
}
let job=0;
transcribe.onclick=async()=>{
  if(!clip||busy||!current)return;
  const id=++job;busy=true;clearResult();progress.value=0;progress.hidden=false;controls();
  say('Decoding audio to 16 kHz mono…');
  try{
    const pcm=await decode16k(clip);
    if(id!==job)return;
    ensureWorker().postMessage({type:'transcribe',pcm:pcm.buffer,...specOf(current)},[pcm.buffer]);
  }catch(e){if(id===job){say('Could not transcribe: '+e.message);stopBusy()}}
};
cancel.onclick=()=>{job++;discardWorker();clearResult();say('Transcription cancelled. Audio is still available.');stopBusy()};
copy.onclick=async()=>{
  if(!transcript)return;
  try{await navigator.clipboard.writeText(transcript);say('Transcript copied.')}catch{say('Copy unavailable. Select the transcript and copy it manually.')}
};
exportBtn.onclick=()=>{
  if(!transcript)return;
  const url=URL.createObjectURL(new Blob([transcript+'\n'],{type:'text/plain;charset=utf-8'}));
  const a=document.createElement('a');a.href=url;a.download='SafariNjema-transcript.txt';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
window.addEventListener('pagehide',()=>{stream?.getTracks().forEach(t=>t.stop());discardWorker();if(audioURL)URL.revokeObjectURL(audioURL)});
controls();
loadRegistry();
