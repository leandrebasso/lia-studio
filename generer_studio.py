#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PROMPT EXÉCUTABLE — LIA STUDIO
==============================

Objectif : créer un studio de musique dans le navigateur, inspiré de Cubase
par l'allure (fond anthracite, pistes colorées, transport, éditeur de notes),
mais gratuit, simple et utilisable par quelqu'un qui n'a jamais fait de MAO.

Ce que le programme produit
---------------------------
1. Une page unique index.html, avec son CSS et son JavaScript inclus.
2. Un manifeste PWA et un service worker : l'application s'installe sur le
   téléphone ou l'ordinateur et fonctionne ensuite hors ligne.
3. Une icône vectorielle, déclinée en PNG pour Android et iOS.
4. Un dossier prêt à être publié tel quel sur GitHub Pages.

Règles de conception
--------------------
- if l'utilisateur ouvre la page : il doit entendre quelque chose en un clic,
  donc un exemple "House" est chargé au premier lancement.
- if l'utilisateur clique une case : le son est posé ou retiré, sans menu.
- if l'utilisateur choisit une piste mélodique : l'éditeur de notes s'ouvre
  en bas, sur une octave, avec la gamme en surbrillance.
- else (piste batterie) : les quatre lignes K, S, H, C restent dans la grille.
- Le tempo, le swing, le volume et les mute/solo sont toujours visibles.
- Une sauvegarde automatique garde le morceau dans le navigateur.
- Un bouton exporte le morceau en fichier WAV, sans serveur.

Le script écrit les fichiers. Il ne dépend d'aucune bibliothèque Python.
Lancer :  python3 generer_studio.py
"""

import os
import shutil
import subprocess

PROJET = "lia-studio"

HTML = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>LIA Studio — séquenceur libre</title>
<meta name="description" content="Un studio de musique simple dans le navigateur : batterie, basse, nappes, lead, export WAV. Gratuit, hors ligne, installable.">
<meta name="theme-color" content="#141417">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="icon-192.png">
<style>
:root{
  --head:176px; --gut:30px;
  --bg:#121215; --panel:#1b1b20; --panel2:#24242b; --panel3:#2d2d36;
  --line:#34343d; --txt:#dcdce4; --dim:#8d8d99; --acc:#e08a3c; --acc2:#f4ae6a;
  --blue:#4a90d9; --green:#4fae7a; --pink:#c1639a;
}
*{box-sizing:border-box}
html,body{height:100%}
body{margin:0;background:var(--bg);color:var(--txt);font:13px/1.35 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased;overflow:hidden}
button,input,select{font:inherit;color:inherit}
.app{display:flex;flex-direction:column;height:100dvh}
.menubar{display:flex;align-items:center;gap:14px;height:36px;padding:0 10px;background:#0e0e11;border-bottom:1px solid #000;flex:0 0 auto}
.brand{display:flex;align-items:center;gap:7px;font-weight:700;letter-spacing:.14em;font-size:12px}
.brand b{color:var(--acc)}
.logo{width:15px;height:15px;display:grid;grid-template-columns:repeat(3,1fr);gap:2px;align-items:end}
.logo i{display:block;background:var(--acc);border-radius:1px}
.logo i:nth-child(1){height:60%}.logo i:nth-child(2){height:100%}.logo i:nth-child(3){height:35%}
.menus{display:flex;gap:2px}
.menus button{background:none;border:0;padding:5px 9px;color:#b9b9c4;border-radius:3px;cursor:pointer;font-size:12px}
.menus button:hover{background:var(--panel2);color:#fff}
.spacer{flex:1}
.ghost{background:var(--panel2);border:1px solid var(--line);border-radius:4px;padding:5px 9px;cursor:pointer;font-size:12px;color:#cfcfd8}
.ghost:hover{border-color:#4a4a55;color:#fff}
.ghost.acc{border-color:#6b4a26;color:var(--acc2)}
.transport{display:flex;align-items:center;gap:10px;padding:8px 10px;background:linear-gradient(#232329,#1c1c21);border-bottom:1px solid #0b0b0e;flex:0 0 auto;flex-wrap:wrap}
.tbtn{width:34px;height:30px;display:grid;place-items:center;background:#2c2c34;border:1px solid #3a3a44;border-bottom-color:#15151a;border-radius:4px;cursor:pointer;color:#e6e6ee}
.tbtn:hover{background:#34343e}
.tbtn.play{background:#3a2a18;border-color:#6b4a26;color:var(--acc2);width:40px}
.tbtn.play.on{background:var(--acc);color:#1a1208;border-color:#f0b070}
.tbtn svg{width:13px;height:13px;fill:currentColor}
.field{display:flex;flex-direction:column;gap:1px;background:#15151a;border:1px solid #2e2e36;border-radius:4px;padding:3px 8px;min-width:64px}
.field span{font-size:9px;letter-spacing:.1em;color:#7d7d89;text-transform:uppercase}
.field input{background:none;border:0;padding:0;width:52px;font-variant-numeric:tabular-nums;font-size:15px;font-weight:600;color:#fff;outline:none}
.field.small{min-width:56px}
.field.small input{width:44px;font-size:12px;font-weight:500}
input[type=range]{-webkit-appearance:none;appearance:none;height:16px;background:none;cursor:pointer}
input[type=range]::-webkit-slider-runnable-track{height:4px;background:#3a3a44;border-radius:2px}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:12px;height:12px;margin-top:-4px;border-radius:50%;background:var(--acc);border:1px solid #1a1a1f}
input[type=range]::-moz-range-track{height:4px;background:#3a3a44;border-radius:2px}
input[type=range]::-moz-range-thumb{width:12px;height:12px;border-radius:50%;background:var(--acc);border:1px solid #1a1a1f}
.meter{width:56px;height:8px;background:#101014;border:1px solid #2c2c34;border-radius:2px;overflow:hidden}
.meter i{display:block;height:100%;width:0;background:linear-gradient(90deg,#4fae7a,#d8c14a 70%,#d4634a);transition:width .06s linear}
.workspace{flex:1;display:flex;flex-direction:column;min-height:0}
.arrange{flex:1;overflow:auto;background:#151519;min-height:120px}
.ruler{display:grid;grid-template-columns:var(--head) 1fr;position:sticky;top:0;z-index:4;background:#1a1a1f;border-bottom:1px solid #0d0d10}
.ruler .rlabel{padding:5px 10px;font-size:10px;letter-spacing:.12em;color:#77778a;text-transform:uppercase;border-right:1px solid #26262e}
.ruler .rgrid{display:grid;padding:0 6px 0 var(--gut);gap:2px;grid-template-columns:repeat(16,minmax(30px,1fr));background:#101014}
.ruler .rgrid div{font-size:9px;color:#6b6b7a;padding:4px 0 3px;text-align:center;border-right:1px solid #1e1e25}
.ruler .rgrid div:nth-child(4n){border-right-color:#33333d;color:#9c9cab}
.track{display:grid;grid-template-columns:var(--head) 1fr;border-bottom:1px solid #101014}
.thead{display:flex;align-items:center;gap:5px;padding:6px 6px;background:#1e1e24;border-right:1px solid #2b2b34;cursor:pointer;position:relative;min-width:0}
.thead::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--c,#666)}
.track.sel .thead{background:#26262e}
.track.sel .thead::before{width:5px}
.tname{font-size:12px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1;padding-left:4px}
.tools{display:flex;gap:3px;align-items:center}
.mini{width:18px;height:18px;display:grid;place-items:center;background:#2a2a31;border:1px solid #383841;border-radius:3px;font-size:9px;font-weight:700;color:#9a9aa6;cursor:pointer;padding:0}
.mini:hover{color:#fff}
.mini.on{background:var(--acc);border-color:#f0b070;color:#1a1208}
.mini.on.solo{background:#7fb6e6;border-color:#a8d0f2;color:#0d1b28}
.tvol{width:44px}
.tlane{background:#1a1a1f;min-width:0;overflow:hidden}
.drums{display:flex;flex-direction:column;gap:1px;padding:3px 0}
.drow{display:grid;grid-template-columns:26px 1fr;align-items:center;gap:4px}
.dlab{font-size:9px;color:#7a7a88;text-align:right;font-weight:700;letter-spacing:.04em}
.cells{display:grid;grid-template-columns:repeat(16,minmax(30px,1fr));gap:2px;padding-right:6px}
.cell{height:22px;background:#25252e;border:1px solid #31313b;border-radius:2px;cursor:pointer;position:relative}
.cell:hover{border-color:#55555f}
.cell.beat{background:#242430}
.cell.on{background:var(--c,#e08a3c);border-color:var(--c,#e08a3c);box-shadow:0 0 7px -1px var(--c,#e08a3c)}
.cell.muted{opacity:.32}
.cell.cur{outline:1px solid #ffffff55;outline-offset:-1px}
.mlane{padding:4px 0 6px}
.mlane .cells{padding-left:var(--gut)}
.mlane .cells{height:46px}
.mel{height:46px;background:#212129}
.mel i{position:absolute;left:2px;right:2px;height:9%;min-height:4px;border-radius:2px;background:var(--c,#4a90d9);opacity:.95}
.mel.on i{box-shadow:0 0 8px -1px var(--c,#4a90d9)}
.editor{flex:0 0 268px;display:flex;flex-direction:column;background:#16161a;border-top:1px solid #000;min-height:0}
.edhead{display:flex;align-items:center;gap:10px;padding:6px 10px;background:#1d1d23;border-bottom:1px solid #2b2b34;flex:0 0 auto;flex-wrap:wrap}
.edhead h2{margin:0;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#9a9aaa;font-weight:600}
.edhead .tag{font-size:11px;color:#e8e8f0;background:#2a2a32;border:1px solid #3a3a44;border-radius:3px;padding:2px 7px}
.rollwrap{flex:1;overflow:auto;padding:4px 6px 10px}
.roll{display:flex;flex-direction:column;gap:1px;min-width:520px}
.rrow{display:grid;grid-template-columns:48px repeat(16,minmax(24px,1fr));gap:2px}
.rlab{font-size:9px;color:#6f6f7d;text-align:right;padding-right:4px;line-height:20px;font-variant-numeric:tabular-nums}
.rcell{height:20px;background:#24242c;border:1px solid #2f2f39;border-radius:2px;cursor:pointer}
.rcell.inscale{background:#232330}
.rcell.beat{background:#282833}
.rcell:hover{border-color:#5a5a68}
.rcell.cur{outline:1px solid #ffffff55;outline-offset:-1px}
.rcell.on{background:var(--c,#4a90d9);border-color:#fff3;box-shadow:0 0 8px -1px var(--c,#4a90d9)}
.empty{padding:18px;color:#7a7a88;font-size:12px;text-align:center}
.status{flex:0 0 auto;display:flex;align-items:center;gap:12px;padding:4px 10px;background:#0e0e11;border-top:1px solid #26262e;font-size:10.5px;color:#6f6f7d}
.status b{color:#9a9aa8;font-weight:500}
.toast{position:fixed;left:50%;bottom:18px;transform:translateX(-50%) translateY(20px);background:#2a2a33;border:1px solid #45454f;color:#fff;padding:8px 14px;border-radius:5px;font-size:12px;opacity:0;pointer-events:none;transition:.25s;z-index:50}
.toast.show{opacity:1;transform:translateX(-50%) translateY(0)}
@media (max-width:720px){
  :root{--head:118px; --gut:22px}
  .menubar{height:32px;gap:8px;padding:0 6px}
  .menus button{padding:4px 6px;font-size:11px}
  .transport{gap:6px;padding:6px}
  .field{min-width:54px;padding:2px 6px}
  .field.small{display:none}
  .ruler{grid-template-columns:118px 1fr}
  .track{grid-template-columns:118px 1fr}
  .thead{padding:5px 6px;gap:4px}
  .tname{font-size:11px}
  .tvol{width:34px}
  .drow{grid-template-columns:18px 1fr}
  .rrow{grid-template-columns:38px repeat(16,minmax(26px,1fr))}
  .editor{flex-basis:228px}
  .meter{width:40px}
}
</style>
</head>
<body>
<div class="app">
  <header class="menubar">
    <div class="brand"><span class="logo"><i></i><i></i><i></i></span><span>LIA <b>STUDIO</b></span></div>
    <nav class="menus">
      <button id="btnNew" title="Repartir d'une page vide">Nouveau</button>
      <button id="btnDemo" title="Charger un exemple">Exemples</button>
      <button id="btnSave" title="Sauvegarder dans le navigateur">Sauver</button>
      <button id="btnHelp" title="Aide rapide">Aide</button>
    </nav>
    <div class="spacer"></div>
    <button class="ghost acc" id="btnWav">Export WAV</button>
    <button class="ghost" id="btnInstall" hidden>Installer</button>
  </header>

  <div class="transport">
    <button class="tbtn play" id="btnPlay" title="Lecture (espace)"><svg viewBox="0 0 16 16"><path d="M4 2l10 6-10 6z"/></svg></button>
    <button class="tbtn" id="btnStop" title="Arrêt"><svg viewBox="0 0 16 16"><rect x="3" y="3" width="10" height="10"/></svg></button>
    <div class="field" title="Tempo en battements par minute"><span>Tempo</span><input id="tempo" type="number" min="50" max="190" step="1" value="112"></div>
    <div class="field small" title="Décalage des temps faibles"><span>Swing</span><input id="swing" type="range" min="0" max="60" value="8"></div>
    <div class="field" title="Volume général"><span>Master</span><input id="master" type="range" min="0" max="100" value="80" style="width:70px"></div>
    <div class="meter" title="Niveau de sortie"><i id="meterBar"></i></div>
    <div class="spacer"></div>
    <select id="preset" class="ghost" title="Charger un exemple" style="padding:6px 8px">
      <option value="">— Exemple —</option>
      <option value="house">House</option>
      <option value="synthwave">Synthwave</option>
      <option value="lofi">Lo-fi</option>
      <option value="vide">Nappe seule</option>
    </select>
  </div>

  <div class="workspace">
    <div class="arrange" id="arrange">
      <div class="ruler"><div class="rlabel">Pistes</div><div class="rgrid" id="rgrid"></div></div>
      <div id="tracks"></div>
    </div>
    <section class="editor">
      <div class="edhead">
        <h2>Éditeur de notes</h2>
        <span class="tag" id="edTrack">Basse</span>
        <button class="ghost" id="btnClear" style="padding:3px 8px">Effacer la piste</button>
        <div class="spacer"></div>
        <label style="font-size:11px;color:#8d8d99">Gamme
          <select id="scale" class="ghost" style="padding:3px 6px">
            <option value="minor">Mineure</option>
            <option value="major">Majeure</option>
            <option value="penta">Pentatonique</option>
            <option value="chroma">Chromatique</option>
          </select>
        </label>
      </div>
      <div class="rollwrap"><div class="roll" id="roll"></div></div>
    </section>
  </div>

  <footer class="status">
    <b id="stInfo">Prêt</b>
    <span id="stHint">Cliquez dans la grille pour poser des notes. Espace = lecture.</span>
    <div class="spacer"></div>
    <span id="stSaved">Sauvegarde auto</span>
  </footer>
</div>
<div class="toast" id="toast"></div>
<script>
(function(){
"use strict";
var $=function(s){return document.querySelector(s)};
var STEPS=16, DRUMS=['kick','snare','hat','clap'], DL={kick:'K',snare:'S',hat:'H',clap:'C'};
var SCALES={minor:[0,2,3,5,7,8,10],major:[0,2,4,5,7,9,11],penta:[0,2,4,7,9],chroma:[0,1,2,3,4,5,6,7,8,9,10,11]};
var NOTE=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'];
var STORE='lia-studio-v1';
function zeros(){var a=[];for(var i=0;i<STEPS;i++)a.push(0);return a}
function nulls(){var a=[];for(var i=0;i<STEPS;i++)a.push(null);return a}

var state={
  tempo:112,swing:8,master:0.8,scale:'minor',sel:1,playing:false,step:-1,
  tracks:[
    {id:'drums',name:'Batterie',type:'drums',color:'#e08a3c',vol:0.9,mute:false,solo:false,
     lanes:{kick:zeros(),snare:zeros(),hat:zeros(),clap:zeros()}},
    {id:'bass',name:'Basse',type:'synth',preset:'bass',base:36,color:'#4a90d9',vol:0.85,mute:false,solo:false,notes:nulls()},
    {id:'pad',name:'Nappe',type:'synth',preset:'pad',base:48,color:'#4fae7a',vol:0.72,mute:false,solo:false,notes:nulls()},
    {id:'lead',name:'Lead',type:'synth',preset:'lead',base:60,color:'#c1639a',vol:0.78,mute:false,solo:false,notes:nulls()}
  ]
};

var PATTERNS={
  house:{tempo:124,swing:10,
    drums:{kick:[0,4,8,12],snare:[4,12],hat:[2,6,10,14],clap:[12]},
    bass:{0:36,3:36,6:43,8:36,11:48,14:43},
    pad:{0:48,8:55},
    lead:{2:72,6:69,10:67,14:64}},
  synthwave:{tempo:108,swing:0,
    drums:{kick:[0,8],snare:[4,12],hat:[0,2,4,6,8,10,12,14],clap:[]},
    bass:{0:36,2:36,4:43,6:41,8:36,10:36,12:43,14:46},
    pad:{0:48,8:53},
    lead:{0:69,2:72,4:69,6:67,8:69,10:72,12:69,14:67}},
  lofi:{tempo:82,swing:36,
    drums:{kick:[0,10],snare:[4,12],hat:[2,6,9,14],clap:[12]},
    bass:{0:36,7:36,10:41},
    pad:{0:52,8:48},
    lead:{3:67,11:64}},
  vide:{tempo:70,swing:0,
    drums:{kick:[],snare:[],hat:[],clap:[]},
    bass:{0:36},
    pad:{0:48,8:55},
    lead:{4:72,12:67}}
};

/* ---------- audio ---------- */
var actx=null, masterGain=null, comp=null, analyser=null, noiseCache=new WeakMap();
var timer=null, nextTime=0, counter=0, queue=[];

function makeNoise(c){
  var b=c.createBuffer(1,Math.floor(c.sampleRate*0.6),c.sampleRate),d=b.getChannelData(0);
  for(var i=0;i<d.length;i++) d[i]=Math.random()*2-1;
  return b;
}
function noise(c){
  if(!noiseCache.has(c)) noiseCache.set(c,makeNoise(c));
  return noiseCache.get(c);
}
function ensureAudio(){
  if(actx) return actx;
  var AC=window.AudioContext||window.webkitAudioContext;
  actx=new AC();
  masterGain=actx.createGain(); masterGain.gain.value=state.master;
  comp=actx.createDynamicsCompressor();
  comp.threshold.value=-16; comp.knee.value=18; comp.ratio.value=4; comp.attack.value=0.004; comp.release.value=0.2;
  analyser=actx.createAnalyser(); analyser.fftSize=512;
  masterGain.connect(comp); comp.connect(analyser); analyser.connect(actx.destination);
  return actx;
}
function kick(c,dest,t,g){
  var o=c.createOscillator(),v=c.createGain();
  o.type='sine'; o.frequency.setValueAtTime(150,t); o.frequency.exponentialRampToValueAtTime(44,t+0.13);
  v.gain.setValueAtTime(0.0001,t); v.gain.linearRampToValueAtTime(0.95*g,t+0.006); v.gain.exponentialRampToValueAtTime(0.0001,t+0.4);
  o.connect(v); v.connect(dest); o.start(t); o.stop(t+0.45);
}
function snare(c,dest,t,g){
  var n=c.createBufferSource(),hp=c.createBiquadFilter(),v=c.createGain();
  n.buffer=noise(c); hp.type='highpass'; hp.frequency.value=1500;
  v.gain.setValueAtTime(0.65*g,t); v.gain.exponentialRampToValueAtTime(0.0001,t+0.19);
  n.connect(hp); hp.connect(v); v.connect(dest); n.start(t); n.stop(t+0.22);
  var o=c.createOscillator(),w=c.createGain();
  o.type='triangle'; o.frequency.setValueAtTime(195,t);
  w.gain.setValueAtTime(0.3*g,t); w.gain.exponentialRampToValueAtTime(0.0001,t+0.12);
  o.connect(w); w.connect(dest); o.start(t); o.stop(t+0.14);
}
function hat(c,dest,t,g){
  var n=c.createBufferSource(),hp=c.createBiquadFilter(),v=c.createGain();
  n.buffer=noise(c); hp.type='highpass'; hp.frequency.value=7800;
  v.gain.setValueAtTime(0.32*g,t); v.gain.exponentialRampToValueAtTime(0.0001,t+0.055);
  n.connect(hp); hp.connect(v); v.connect(dest); n.start(t); n.stop(t+0.07);
}
function clap(c,dest,t,g){
  for(var i=0;i<3;i++){
    var tt=t+i*0.012, n=c.createBufferSource(), bp=c.createBiquadFilter(), v=c.createGain();
    n.buffer=noise(c); bp.type='bandpass'; bp.frequency.value=1300; bp.Q.value=1.2;
    v.gain.setValueAtTime(0.5*g,tt); v.gain.exponentialRampToValueAtTime(0.0001,tt+0.03);
    n.connect(bp); bp.connect(v); v.connect(dest); n.start(tt); n.stop(tt+0.04);
  }
}
function synth(c,dest,t,midi,dur,preset,g){
  var f=440*Math.pow(2,(midi-69)/12);
  var v=c.createGain(), flt=c.createBiquadFilter();
  flt.type='lowpass';
  if(preset==='bass'){
    var o=c.createOscillator(); o.type='sawtooth'; o.frequency.value=f;
    flt.frequency.setValueAtTime(900,t); flt.frequency.exponentialRampToValueAtTime(230,t+0.18); flt.Q.value=1;
    v.gain.setValueAtTime(0.0001,t); v.gain.linearRampToValueAtTime(0.42*g,t+0.008);
    v.gain.exponentialRampToValueAtTime(0.0001,t+dur+0.05);
    o.connect(flt); flt.connect(v); v.connect(dest); o.start(t); o.stop(t+dur+0.08);
  } else if(preset==='pad'){
    [0,7,-7].forEach(function(det){
      var o=c.createOscillator(); o.type='sawtooth'; o.frequency.value=f; o.detune.value=det;
      var w=c.createGain(); w.gain.value=det===7?0.5:1;
      o.connect(w); w.connect(flt); o.start(t); o.stop(t+dur+0.6);
    });
    flt.frequency.value=1150; flt.Q.value=0.6;
    v.gain.setValueAtTime(0.0001,t); v.gain.linearRampToValueAtTime(0.16*g,t+0.16);
    v.gain.setValueAtTime(0.16*g,t+Math.max(0.17,dur-0.15)); v.gain.exponentialRampToValueAtTime(0.0001,t+dur+0.55);
    flt.connect(v); v.connect(dest);
  } else {
    var a=c.createOscillator(), b=c.createOscillator();
    a.type='square'; a.frequency.value=f;
    b.type='triangle'; b.frequency.value=f*2;
    var bw=c.createGain(); bw.gain.value=0.35;
    flt.frequency.value=2900; flt.Q.value=0.9;
    v.gain.setValueAtTime(0.0001,t); v.gain.linearRampToValueAtTime(0.2*g,t+0.012);
    v.gain.exponentialRampToValueAtTime(0.0001,t+dur+0.08);
    a.connect(flt); b.connect(bw); bw.connect(flt); flt.connect(v); v.connect(dest);
    a.start(t); a.stop(t+dur+0.1); b.start(t); b.stop(t+dur+0.1);
  }
}

function stepDur(){ return 60/state.tempo/4; }
function anySolo(){ return state.tracks.some(function(t){return t.solo}); }
function swingOf(i){ return (i%2) ? stepDur()*state.swing/100*0.45 : 0; }

function scheduleStep(c,dest,s,t){
  var sd=stepDur(), solo=anySolo();
  state.tracks.forEach(function(tr){
    if(tr.mute || (solo && !tr.solo)) return;
    var g=tr.vol;
    if(tr.type==='drums'){
      if(tr.lanes.kick[s]) kick(c,dest,t,g);
      if(tr.lanes.snare[s]) snare(c,dest,t,g);
      if(tr.lanes.hat[s]) hat(c,dest,t,g);
      if(tr.lanes.clap[s]) clap(c,dest,t,g);
    } else {
      var n=tr.notes[s];
      if(n!==null && n!==undefined){
        var len=tr.preset==='pad'?sd*4:(tr.preset==='bass'?sd*0.9:sd*0.72);
        synth(c,dest,t,n,len,tr.preset,g);
      }
    }
  });
}

function scheduler(){
  if(!state.playing) return;
  var sd=stepDur();
  while(nextTime < actx.currentTime + 0.12){
    var s=counter%STEPS, t=nextTime+swingOf(counter);
    queue.push({s:s,t:t});
    scheduleStep(actx,masterGain,s,t);
    nextTime+=sd; counter++;
  }
}

/* ---------- ui ---------- */
var curEls=[];
function setStep(s){
  curEls.forEach(function(el){el.classList.remove('cur')});
  curEls=[];
  if(s<0) return;
  var list=document.querySelectorAll('.cell[data-step="'+s+'"], .rcell[data-step="'+s+'"]');
  for(var i=0;i<list.length;i++){ list[i].classList.add('cur'); curEls.push(list[i]); }
}
function paintMeter(){
  if(!analyser) return;
  var a=new Uint8Array(analyser.fftSize); analyser.getByteTimeDomainData(a);
  var sum=0; for(var i=0;i<a.length;i++){ var d=(a[i]-128)/128; sum+=d*d; }
  var rms=Math.sqrt(sum/a.length), pct=Math.min(100,rms*260);
  $('#meterBar').style.width=pct+'%';
}
function uiLoop(){
  if(state.playing && actx){
    while(queue.length && queue[0].t <= actx.currentTime){
      var q=queue.shift(); state.step=q.s; setStep(q.s);
    }
    paintMeter();
    requestAnimationFrame(uiLoop);
  } else { paintMeter(); }
}
function renderRuler(){
  var h=''; for(var i=0;i<STEPS;i++) h+='<div>'+((i%4===0)?(i/4+1):'')+'</div>';
  $('#rgrid').innerHTML=h;
}
function renderTracks(){
  var solo=anySolo();
  var html=state.tracks.map(function(tr,ti){
    var sel=(state.sel===ti)?' sel':'';
    var muted=tr.mute||(solo&&!tr.solo);
    var body='';
    if(tr.type==='drums'){
      body='<div class="tlane drums" style="--c:'+tr.color+'">'+DRUMS.map(function(l){
        return '<div class="drow"><span class="dlab">'+DL[l]+'</span><div class="cells">'+tr.lanes[l].map(function(v,s){
          return '<div class="cell'+(v?' on':'')+(s%4===0?' beat':'')+(tr.mute?' muted':'')+'" data-kind="drum" data-track="'+ti+'" data-lane="'+l+'" data-step="'+s+'" style="--c:'+tr.color+'"></div>';
        }).join('')+'</div></div>';
      }).join('')+'</div>';
    } else {
      body='<div class="tlane mlane" style="--c:'+tr.color+'"><div class="cells">'+Array.from({length:STEPS},function(_,s){
        var n=tr.notes[s], on=(n!==null&&n!==undefined), pos=0;
        if(on){ var r=Math.max(0,Math.min(12,n-tr.base)); pos=(r/12)*84; }
        return '<div class="cell mel'+(on?' on':'')+(s%4===0?' beat':'')+'" data-kind="lane" data-track="'+ti+'" data-step="'+s+'" style="--c:'+tr.color+'">'+(on?'<i style="bottom:'+pos+'%"></i>':'')+'</div>';
      }).join('')+'</div></div>';
    }
    return '<div class="track'+sel+'" data-track="'+ti+'">'
      +'<div class="thead" data-kind="head" data-track="'+ti+'" style="--c:'+tr.color+'">'
      +'<span class="tname">'+tr.name+'</span>'
      +'<span class="tools">'
      +'<button class="mini m'+(tr.mute?' on':'')+'" data-kind="mute" data-track="'+ti+'" title="Muet">M</button>'
      +'<button class="mini s'+(tr.solo?' on':'')+'" data-kind="solo" data-track="'+ti+'" title="Solo">S</button>'
      +'<input class="tvol" type="range" min="0" max="100" value="'+Math.round(tr.vol*100)+'" data-kind="vol" data-track="'+ti+'" title="Volume">'
      +'</span></div>'+body+'</div>';
  }).join('');
  $('#tracks').innerHTML=html;
  setStep(state.step);
}
function renderRoll(){
  var tr=state.tracks[state.sel];
  $('#edTrack').textContent=tr.name;
  if(tr.type!=='synth'){
    $('#roll').innerHTML='<div class="empty">La batterie se programme dans la grille du haut.<br>Sélectionnez Basse, Nappe ou Lead pour écrire des notes.</div>';
    return;
  }
  var scale=SCALES[state.scale]||SCALES.minor, h='';
  for(var r=12;r>=0;r--){
    var midi=tr.base+r, pc=((midi%12)+12)%12, nm=NOTE[pc]+(Math.floor(midi/12)-1);
    var ins=scale.indexOf(pc)>=0;
    h+='<div class="rrow"><div class="rlab">'+nm+'</div>';
    for(var s=0;s<STEPS;s++){
      var on=(tr.notes[s]===midi);
      h+='<div class="rcell'+(ins?' inscale':'')+(s%4===0?' beat':'')+(on?' on':'')+'" data-kind="roll" data-step="'+s+'" data-midi="'+midi+'" style="--c:'+tr.color+'"></div>';
    }
    h+='</div>';
  }
  $('#roll').innerHTML=h;
  setStep(state.step);
}
function render(){ renderRuler(); renderTracks(); renderRoll(); }

/* ---------- actions ---------- */
function toast(msg,ms){
  var el=$('#toast'); el.textContent=msg; el.classList.add('show');
  clearTimeout(toast._t); toast._t=setTimeout(function(){el.classList.remove('show')}, ms||2600);
}
function save(){
  try{
    localStorage.setItem(STORE, JSON.stringify({
      tempo:state.tempo,swing:state.swing,master:state.master,scale:state.scale,sel:state.sel,
      tracks:state.tracks
    }));
    var d=new Date(), hh=('0'+d.getHours()).slice(-2), mm=('0'+d.getMinutes()).slice(-2);
    $('#stSaved').textContent='Sauvegardé à '+hh+':'+mm;
  }catch(e){}
}
function load(){
  try{
    var raw=localStorage.getItem(STORE); if(!raw) return false;
    var d=JSON.parse(raw); if(!d||!d.tracks||d.tracks.length!==4) return false;
    state.tempo=d.tempo||112; state.swing=(d.swing!=null)?d.swing:8; state.master=(d.master!=null)?d.master:0.8;
    state.scale=d.scale||'minor'; state.sel=(d.sel!=null)?d.sel:1;
    d.tracks.forEach(function(t,i){
      var cur=state.tracks[i];
      cur.vol=(t.vol!=null)?t.vol:cur.vol; cur.mute=!!t.mute; cur.solo=!!t.solo;
      if(cur.type==='drums'&&t.lanes){ DRUMS.forEach(function(l){ if(t.lanes[l]&&t.lanes[l].length===STEPS) cur.lanes[l]=t.lanes[l].slice(); }); }
      if(cur.type==='synth'&&t.notes&&t.notes.length===STEPS) cur.notes=t.notes.slice();
    });
    return true;
  }catch(e){ return false; }
}
function applyPattern(name){
  var p=PATTERNS[name]; if(!p) return;
  state.tempo=p.tempo; state.swing=p.swing;
  DRUMS.forEach(function(l){ var arr=p.drums[l]||[]; state.tracks[0].lanes[l]=zeros(); arr.forEach(function(s){ if(s>=0&&s<STEPS) state.tracks[0].lanes[l][s]=1; }); });
  ['bass','pad','lead'].forEach(function(id,idx){
    var tr=state.tracks[idx+1], src=p[id]||{}; tr.notes=nulls();
    Object.keys(src).forEach(function(s){ var st=+s; if(st>=0&&st<STEPS) tr.notes[st]=src[s]; });
  });
  $('#tempo').value=state.tempo; $('#swing').value=state.swing; $('#master').value=Math.round(state.master*100); $('#scale').value=state.scale;
  render(); save();
}
function blank(){
  DRUMS.forEach(function(l){ state.tracks[0].lanes[l]=zeros(); });
  state.tracks.forEach(function(t){ if(t.type==='synth') t.notes=nulls(); });
  render(); save(); toast('Page vide. À vous de jouer.');
}
function play(){
  ensureAudio();
  if(actx.state==='suspended') actx.resume();
  if(state.playing) stop();
  state.playing=true; $('#btnPlay').classList.add('on');
  state.step=-1; queue=[]; counter=0; nextTime=actx.currentTime+0.08;
  clearInterval(timer); timer=setInterval(scheduler,25); scheduler();
  requestAnimationFrame(uiLoop);
  $('#stInfo').textContent='Lecture';
}
function stop(){
  clearInterval(timer); timer=null; state.playing=false; state.step=-1;
  $('#btnPlay').classList.remove('on'); setStep(-1); queue=[];
  $('#stInfo').textContent='Arrêté';
}
function preview(midi){
  ensureAudio(); if(actx.state==='suspended') actx.resume();
  var tr=state.tracks[state.sel];
  synth(actx,masterGain,actx.currentTime+0.01,midi,0.35,tr.preset,0.55);
}
function encodeWav(buffer){
  var numCh=buffer.numberOfChannels, len=buffer.length, sr=buffer.sampleRate;
  var ab=new ArrayBuffer(44+len*numCh*2), v=new DataView(ab), o=0;
  function ws(str){ for(var i=0;i<str.length;i++) v.setUint8(o+i,str.charCodeAt(i)); }
  ws('RIFF'); v.setUint32(4,36+len*numCh*2,true); v.setUint32(8,0,true);
  o=8; ws('WAVE'); o=12; ws('fmt '); v.setUint32(16,16,true); v.setUint16(20,1,true); v.setUint16(22,numCh,true);
  v.setUint32(24,sr,true); v.setUint32(28,sr*numCh*2,true); v.setUint16(32,numCh*2,true); v.setUint16(34,16,true);
  o=36; ws('data'); v.setUint32(40,len*numCh*2,true);
  var off=44, chans=[];
  for(var c=0;c<numCh;c++) chans.push(buffer.getChannelData(c));
  for(var i=0;i<len;i++){
    for(var ch=0;ch<numCh;ch++){
      var s=chans[ch][i]; s=Math.max(-1,Math.min(1,s));
      v.setInt16(off, s<0?s*0x8000:s*0x7FFF, true); off+=2;
    }
  }
  return new Blob([ab],{type:'audio/wav'});
}
function exportWav(){
  if(!window.OfflineAudioContext){ toast('Export indisponible sur ce navigateur.'); return; }
  toast('Rendu du fichier audio…',4000);
  var sd=stepDur(), dur=STEPS*2*sd+1.8, sr=44100;
  var oc=new OfflineAudioContext(2,Math.ceil(sr*dur),sr);
  var mg=oc.createGain(); mg.gain.value=state.master;
  var cp=oc.createDynamicsCompressor();
  cp.threshold.value=-16; cp.knee.value=18; cp.ratio.value=4; cp.attack.value=0.004; cp.release.value=0.2;
  mg.connect(cp); cp.connect(oc.destination);
  for(var i=0;i<STEPS*2;i++) scheduleStep(oc,mg,i%STEPS,0.05+i*sd+swingOf(i));
  oc.startRendering().then(function(buf){
    var blob=encodeWav(buf), url=URL.createObjectURL(blob), a=document.createElement('a');
    a.href=url; a.download='lia-studio.wav'; document.body.appendChild(a); a.click();
    setTimeout(function(){ URL.revokeObjectURL(url); a.remove(); },1500);
    toast('Fichier WAV téléchargé.');
  }).catch(function(){ toast('Le rendu a échoué. Réessayez.'); });
}

/* ---------- events ---------- */
$('#tracks').addEventListener('click',function(e){
  var el=e.target.closest('[data-kind]'); if(!el) return;
  var ti=+el.dataset.track, tr=state.tracks[ti], kind=el.dataset.kind, s=+el.dataset.step;
  if(kind==='drum'){ var l=el.dataset.lane; tr.lanes[l][s]=tr.lanes[l][s]?0:1; el.classList.toggle('on'); save(); return; }
  if(kind==='head'||kind==='lane'){ state.sel=ti; render(); save(); return; }
  if(kind==='mute'){ tr.mute=!tr.mute; render(); save(); return; }
  if(kind==='solo'){ tr.solo=!tr.solo; render(); save(); return; }
});
$('#tracks').addEventListener('input',function(e){
  var el=e.target; if(el.dataset.kind!=='vol') return;
  var tr=state.tracks[+el.dataset.track]; tr.vol=+el.value/100; save();
});
$('#roll').addEventListener('click',function(e){
  var el=e.target.closest('.rcell'); if(!el) return;
  var tr=state.tracks[state.sel]; if(tr.type!=='synth') return;
  var s=+el.dataset.step, midi=+el.dataset.midi;
  if(tr.notes[s]===midi){ tr.notes[s]=null; }
  else { tr.notes[s]=midi; preview(midi); }
  renderTracks(); renderRoll(); save();
});
$('#btnPlay').addEventListener('click',function(){ state.playing?stop():play(); });
$('#btnStop').addEventListener('click',stop);
$('#tempo').addEventListener('change',function(){
  var v=Math.round(+this.value||112); v=Math.max(50,Math.min(190,v)); this.value=v; state.tempo=v; save();
});
$('#swing').addEventListener('input',function(){ state.swing=+this.value; save(); });
$('#master').addEventListener('input',function(){
  state.master=+this.value/100;
  if(masterGain) masterGain.gain.setTargetAtTime(state.master,actx.currentTime,0.02);
  save();
});
$('#scale').addEventListener('change',function(){ state.scale=this.value; renderRoll(); save(); });
$('#preset').addEventListener('change',function(){
  if(this.value){ applyPattern(this.value); toast('Exemple « '+this.options[this.selectedIndex].text+' » chargé.'); this.value=''; }
});
$('#btnNew').addEventListener('click',function(){ if(state.playing) stop(); blank(); });
$('#btnDemo').addEventListener('click',function(){ applyPattern('house'); $('#preset').value=''; toast('Exemple House chargé.'); });
$('#btnSave').addEventListener('click',function(){ save(); toast('Projet sauvegardé dans ce navigateur.'); });
$('#btnHelp').addEventListener('click',function(){
  toast('Cliquez une case pour un son. Choisissez Basse, Nappe ou Lead, puis cliquez dans l’éditeur. Espace = lecture.',6000);
});
$('#btnWav').addEventListener('click',exportWav);
document.addEventListener('keydown',function(e){
  if(e.code==='Space' && !/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)){
    e.preventDefault(); state.playing?stop():play();
  }
});
var deferred=null;
window.addEventListener('beforeinstallprompt',function(e){ e.preventDefault(); deferred=e; $('#btnInstall').hidden=false; });
$('#btnInstall').addEventListener('click',function(){
  if(!deferred) return; deferred.prompt(); deferred.userChoice.then(function(){ deferred=null; $('#btnInstall').hidden=true; });
});
window.addEventListener('load',function(){
  if('serviceWorker' in navigator){ navigator.serviceWorker.register('sw.js').catch(function(){}); }
});

/* ---------- init ---------- */
var restored=load();
$('#tempo').value=state.tempo; $('#swing').value=state.swing; $('#master').value=Math.round(state.master*100); $('#scale').value=state.scale;
render();
if(!restored){ applyPattern('house'); setTimeout(function(){ toast('Exemple House chargé. Appuyez sur lecture.'); },400); }
$('#stInfo').textContent='Prêt';
})();
</script>
</body>
</html>
"""

MANIFESTE = r"""{
  "name": "LIA Studio — séquenceur libre",
  "short_name": "LIA Studio",
  "description": "Un studio de musique simple dans le navigateur : batterie, basse, nappes, lead, export WAV. Gratuit et hors ligne.",
  "start_url": "./",
  "scope": "./",
  "display": "standalone",
  "orientation": "any",
  "background_color": "#121215",
  "theme_color": "#141417",
  "lang": "fr",
  "categories": ["music", "productivity"],
  "icons": [
    {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
    {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
    {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
  ]
}
"""

SERVICE_WORKER = r"""const CACHE = 'lia-studio-v2';
const FILES = ['./', './index.html', './manifest.webmanifest', './icon.svg', './icon-192.png', './icon-512.png'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;

  if (req.mode === 'navigate') {
    e.respondWith(
      fetch(req).then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put('./index.html', copy));
        return res;
      }).catch(() => caches.match('./index.html'))
    );
    return;
  }

  e.respondWith(
    caches.match(req).then((hit) => hit || fetch(req).then((res) => {
      const copy = res.clone();
      caches.open(CACHE).then((c) => c.put(req, copy));
      return res;
    }))
  );
});
"""

ICONE = r"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <rect width="512" height="512" rx="96" fill="#141417"/>
  <g fill="#e08a3c">
    <rect x="96" y="206" width="36" height="100" rx="10"/>
    <rect x="152" y="150" width="36" height="212" rx="10"/>
    <rect x="208" y="188" width="36" height="136" rx="10"/>
    <rect x="264" y="112" width="36" height="288" rx="10"/>
    <rect x="320" y="172" width="36" height="168" rx="10"/>
    <rect x="376" y="228" width="36" height="56" rx="10"/>
  </g>
</svg>
"""

NOTICE = r"""# LIA Studio

Un studio de musique simple dans le navigateur, inspiré de l'allure de Cubase :
fond anthracite, pistes colorées, transport, éditeur de notes. Gratuit, sans
compte, installable et utilisable hors ligne.

**En ligne :** https://leandrebasso.github.io/lia-studio/

## Ce qu'on peut faire

- Programmer une batterie (grosse caisse, caisse claire, charleston, clap) sur 16 pas.
- Écrire une basse, une nappe et un lead dans l'éditeur de notes.
- Régler le tempo, le swing, le volume de chaque piste, les mute et solo.
- Charger quatre exemples : House, Synthwave, Lo-fi, Nappe seule.
- Exporter le morceau en fichier WAV.
- Retrouver son travail à la réouverture : sauvegarde automatique dans le navigateur.

## Commandes

| Action | Comment |
|---|---|
| Lecture / arrêt | Bouton triangle, ou barre d'espace |
| Poser un son | Cliquer une case de la grille |
| Écrire une note | Cliquer l'en-tête Basse, Nappe ou Lead, puis une case de l'éditeur |
| Changer de piste | Cliquer son nom à gauche |
| Muet / solo | Boutons M et S de la piste |
| Exemple | Menu « Exemple » dans la barre de transport |
| Fichier audio | Bouton « Export WAV » |

## Installation

- **iPhone / iPad :** ouvrir le lien dans Safari, Partager, « Sur l'écran d'accueil ».
- **Android / Chrome :** ouvrir le lien, puis « Installer l'application ».
- **Ordinateur :** icône d'installation dans la barre d'adresse.

Une fois installée, l'application fonctionne sans connexion.

## Fichiers

- `index.html` — l'application entière (HTML, CSS, JavaScript, sons synthétisés).
- `manifest.webmanifest`, `sw.js` — installation et cache hors ligne.
- `icon.svg`, `icon-192.png`, `icon-512.png` — icônes.

Le script `generer_studio.py` livré avec le projet régénère tous ces fichiers.

## Technique

Les sons sont synthétisés à la volée avec la Web Audio API : aucun échantillon
n'est téléchargé, la page reste légère. Le séquenceur utilise une horloge à
avance (lookahead) pour rester régulier, et l'export WAV passe par un rendu
hors ligne du même moteur audio.
"""

FICHIERS = [
    ("index.html", HTML),
    ("manifest.webmanifest", MANIFESTE),
    ("sw.js", SERVICE_WORKER),
    ("icon.svg", ICONE),
    ("README.md", NOTICE),
]


def ecrire(nom, contenu):
    """Écrit un fichier texte dans le dossier du projet."""
    chemin = os.path.join(PROJET, nom)
    with open(chemin, "w", encoding="utf-8") as fichier:
        fichier.write(contenu)
    print("  écrit :", chemin, "(", len(contenu), "caractères )")


def fabriquer_icones():
    """Décline l'icône SVG en PNG si ImageMagick est présent."""
    magick = shutil.which("magick") or shutil.which("convert")
    if not magick:
        print("ImageMagick absent : les icônes PNG sont ignorées.")
        print("L'application fonctionne quand même, l'icône SVG suffit au navigateur.")
        return
    for taille, nom in ((192, "icon-192.png"), (512, "icon-512.png"), (180, "apple-touch-icon.png")):
        source = os.path.join(PROJET, "icon.svg")
        cible = os.path.join(PROJET, nom)
        resultat = subprocess.run([magick, source, "-resize", str(taille) + "x" + str(taille), cible])
        if resultat.returncode == 0:
            print("  icône :", cible)
        else:
            print("  échec pour", cible)


def main():
    print("LIA Studio — génération du studio")
    if os.path.isdir(PROJET):
        print("Le dossier", PROJET, "existe déjà : les fichiers vont être remplacés.")
    else:
        os.makedirs(PROJET)
        print("Dossier créé :", PROJET)

    for nom, contenu in FICHIERS:
        ecrire(nom, contenu)

    fabriquer_icones()

    print("")
    print("Terminé. Trois façons de s'en servir :")
    print("  1. En local :  cd", PROJET, "puis  python3 -m http.server 8000")
    print("     puis ouvrir http://localhost:8000 dans le navigateur.")
    print("  2. Sur GitHub : créer un dépôt public, y déposer les fichiers,")
    print("     puis Settings > Pages > Deploy from a branch > main > / (root).")
    print("  3. En ligne : l'adresse https://leandrebasso.github.io/lia-studio/")
    print("")
    print("Pour créer un morceau : cliquer une case, choisir Basse, Nappe ou Lead,")
    print("cliquer dans l'éditeur de notes, régler le tempo, puis Export WAV.")


if __name__ == "__main__":
    main()
