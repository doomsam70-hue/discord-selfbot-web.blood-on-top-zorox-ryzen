  import os
import re
import asyncio
import threading
import concurrent.futures

import discord
from discord.ext import commands
from flask import Flask, render_template_string, request, jsonify

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>BLOOD LOUD MIC v2.3.0</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@700;900&family=Rajdhani:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{
  --bg:#07000a; --panel:#12010a; --line:#3a0a16; --red:#ff1f3d; --red2:#c4092a;
  --txt:#f7e9ec; --mut:#a6787f; --glow:rgba(255,31,61,.35);
}
*{box-sizing:border-box}
html,body{height:100%}
body{
  margin:0;background:
    radial-gradient(900px 600px at 85% -10%, rgba(255,20,50,.10), transparent 60%),
    radial-gradient(700px 500px at 0% 110%, rgba(255,20,50,.08), transparent 60%),
    var(--bg);
  color:var(--txt);font-family:'Rajdhani','Segoe UI',Arial,sans-serif;
  -webkit-font-smoothing:antialiased;
}
.app{display:flex;min-height:100vh}
/* ---------- SIDEBAR ---------- */
.side{
  width:212px;flex:0 0 212px;padding:18px 14px;
  background:linear-gradient(180deg,#14010a,#0a0006 60%,#15010b);
  border-right:1px solid var(--line);display:flex;flex-direction:column;
}
.logo{text-align:center;line-height:.9;margin-bottom:18px}
.logo .blood{
  font-family:'Orbitron',sans-serif;font-weight:900;font-size:34px;
  color:#fff;letter-spacing:1px;
  text-shadow:0 0 18px rgba(255,31,61,.9),0 2px 0 #7a0618;
}
.logo .loud{
  display:block;font-family:'Orbitron',sans-serif;font-weight:700;font-size:19px;
  color:#ffd9df;letter-spacing:3px;
}
.logo small{display:block;margin-top:6px;color:var(--red);font-size:11px;letter-spacing:3px}
.nav{display:flex;flex-direction:column;gap:6px;margin-top:6px}
.navitem{
  display:flex;align-items:center;gap:10px;padding:9px 12px;border-radius:9px;
  color:#d9bcc2;font-size:14.5px;font-weight:600;cursor:pointer;
  border:1px solid transparent;transition:.18s;
}
.navitem:hover{background:rgba(255,31,61,.08);color:#fff}
.navitem.active{
  background:linear-gradient(90deg,rgba(255,31,61,.35),rgba(255,31,61,.05));
  border-color:rgba(255,31,61,.55);color:#fff;
  box-shadow:0 0 18px rgba(255,31,61,.25) inset,0 0 14px rgba(255,31,61,.15);
}
.navitem .ic{width:18px;text-align:center;color:var(--red);font-size:15px}
.art{
  margin-top:auto;height:250px;border-radius:12px;border:1px solid var(--line);
  background:
    radial-gradient(120px 120px at 50% 30%, rgba(255,31,61,.30), transparent 70%),
    linear-gradient(180deg,#2a0208,#0d0005);
  display:flex;align-items:flex-end;justify-content:center;padding-bottom:10px;
  overflow:hidden;position:relative;
}
.art:after{
  content:"BLOOD";position:absolute;bottom:8px;left:12px;
  font-family:'Orbitron',sans-serif;color:#ff2d4b;font-size:20px;
  text-shadow:0 0 14px rgba(255,31,61,.8);
}
.art .face{
  width:150px;height:150px;border-radius:50%;
  background:radial-gradient(circle at 50% 40%,#ff8a9c,#b3061f 60%,#3a0009);
  filter:blur(1px);opacity:.55;position:absolute;top:26px;
}
/* ---------- MAIN ---------- */
.main{flex:1;display:flex;flex-direction:column;min-width:0}
.topbar{
  display:flex;align-items:center;gap:14px;padding:12px 20px;border-bottom:1px solid var(--line);
  background:linear-gradient(180deg,rgba(255,31,61,.07),transparent);
}
.eyebrow{color:var(--mut);font-size:11px;letter-spacing:4px;text-transform:uppercase;text-align:center;line-height:1.4}
.eyebrow b{display:block;font-family:'Orbitron',sans-serif;font-size:22px;color:#fff;
  text-shadow:0 0 16px rgba(255,31,61,.7);letter-spacing:2px}
.spacer{flex:1}
.louder{
  font-family:'Orbitron',sans-serif;font-style:italic;font-weight:700;color:#ffd0d6;
  font-size:14px;text-shadow:0 0 14px rgba(255,31,61,.8);letter-spacing:1px;
}
.bars{display:flex;align-items:flex-end;gap:3px;height:26px}
.bars i{display:block;width:3px;background:linear-gradient(180deg,#ff6b7d,#c4092a);border-radius:2px;
  animation:eqb 1s infinite ease-in-out}
@keyframes eqb{0%,100%{height:5px}50%{height:24px}}
.winbtns{display:flex;gap:14px;color:#ff8a9c;font-size:14px;opacity:.8}
/* ---------- GRID ---------- */
.wrap{padding:16px 20px 8px;flex:1}
.grid{display:grid;grid-template-columns:1.55fr 1fr .85fr;gap:14px;align-items:start}
.card{
  background:radial-gradient(120% 140% at 0% 0%,#1b0209 0%,#0c0005 70%);
  border:1px solid var(--line);border-radius:13px;padding:14px 16px;
  box-shadow:0 0 0 1px rgba(255,31,61,.04),0 10px 34px rgba(255,0,40,.07),inset 0 0 50px rgba(255,0,40,.03);
}
.card h3{
  margin:0 0 12px;font-size:14px;letter-spacing:.5px;color:#ffe3e7;display:flex;align-items:center;gap:8px;
  font-weight:700;
}
.card h3 .ic{color:var(--red);text-shadow:0 0 10px var(--glow)}
.span2{grid-column:span 2}
.span3{grid-column:span 3}
/* multi bot */
.botrow{display:flex;gap:12px;flex-wrap:wrap}
.botcol{flex:1;min-width:150px}
.botcol label{display:block;font-size:12px;color:#e7c9cf;margin-bottom:5px}
.pw{display:flex;align-items:center;gap:6px;background:#1a0509;border:1px solid #3a0a16;border-radius:7px;padding:6px 8px}
.pw input{flex:1;background:none;border:0;outline:none;color:#ffd9df;font-family:inherit;font-size:13px;letter-spacing:1px;min-width:0}
.pw .eye{cursor:pointer;color:#8c5f68;font-size:13px;user-select:none}
.statuslist{display:flex;flex-direction:column;gap:8px;justify-content:center;min-width:150px}
.stat{display:flex;align-items:center;gap:8px;font-size:13.5px;color:#e8c6cc}
.dot{width:9px;height:9px;border-radius:50%;background:#5a2a33;box-shadow:0 0 0 3px rgba(255,31,61,.06)}
.dot.on{background:#2fd56b;box-shadow:0 0 10px #2fd56b}
.dot.err{background:#ff1f3d;box-shadow:0 0 10px #ff1f3d}
.dot.busy{background:#ffb020;box-shadow:0 0 10px #ffb020}
.row{display:flex;gap:10px;align-items:flex-end;flex-wrap:wrap;margin-top:12px}
.field{flex:1;min-width:170px}
.field label{display:block;font-size:11.5px;color:#c79aa3;margin-bottom:5px;letter-spacing:.5px}
.inp{display:flex;align-items:center;gap:8px;background:#1a0509;border:1px solid #3a0a16;border-radius:7px;padding:8px 10px}
.inp span{color:#ff2d4b;font-weight:700}
.inp input{flex:1;background:none;border:0;outline:none;color:#ffd9df;font-family:inherit;font-size:13px;min-width:0}
.btn{
  border:1px solid #4a0d1a;background:linear-gradient(180deg,#1e0409,#120206);
  color:#ffd7dd;font-family:inherit;font-weight:700;font-size:13px;letter-spacing:.5px;
  padding:9px 14px;border-radius:8px;cursor:pointer;transition:.16s;display:flex;align-items:center;gap:7px;justify-content:center;
}
.btn:hover{border-color:var(--red);box-shadow:0 0 18px rgba(255,31,61,.25);color:#fff}
.btn.primary{
  background:linear-gradient(180deg,#ff2d4b,#b0051e);border-color:#ff5c72;color:#fff;
  box-shadow:0 0 22px rgba(255,31,61,.45);
}
.btn.primary:hover{box-shadow:0 0 30px rgba(255,31,61,.75)}
.btn.danger{background:linear-gradient(180deg,#2a0409,#140206)}
.btn.sm{padding:7px 10px;font-size:12px}
/* sliders */
.sl{display:flex;align-items:center;gap:10px;margin:9px 0}
.sl .nm{width:86px;font-size:12.5px;color:#e2c2c8}
.sl .val{width:52px;text-align:right;font-size:12px;color:#ffb3bf;font-variant-numeric:tabular-nums}
input[type=range]{
  -webkit-appearance:none;appearance:none;flex:1;height:4px;border-radius:3px;outline:none;
  background:linear-gradient(90deg,#ff1f3d var(--p,50%),#3a1017 var(--p,50%));
}
input[type=range]::-webkit-slider-thumb{
  -webkit-appearance:none;width:14px;height:14px;border-radius:50%;
  background:#ff2d4b;border:0;box-shadow:0 0 10px #ff1f3d;cursor:pointer;
}
input[type=range]::-moz-range-thumb{width:14px;height:14px;border:0;border-radius:50%;background:#ff2d4b;box-shadow:0 0 10px #ff1f3d}
.tabs{display:flex;gap:8px;margin-bottom:10px;flex-wrap:wrap}
.tab{
  padding:6px 12px;border-radius:7px;border:1px solid #350912;background:#16030a;color:#c79aa3;
  font-size:12px;cursor:pointer
}
.tab.active{background:linear-gradient(180deg,#ff2d4b,#a8041c);border-color:#ff5c72;color:#fff;box-shadow:0 0 16px rgba(255,31,61,.4)}
.switch{display:flex;align-items:center;gap:8px;font-size:12px;color:#e8c6cc}
.sw{width:38px;height:20px;border-radius:20px;background:#3a0a16;position:relative;cursor:pointer;transition:.2s;border:1px solid #55101f}
.sw i{position:absolute;top:2px;left:2px;width:14px;height:14px;border-radius:50%;background:#7a2a38;transition:.2s}
.sw.on{background:linear-gradient(90deg,#ff2d4b,#b0051e);box-shadow:0 0 16px rgba(255,31,61,.6)}
.sw.on i{left:20px;background:#fff}
/* live mic */
.micbox{text-align:center}
.micico{font-size:40px;color:var(--red);text-shadow:0 0 22px rgba(255,31,61,.9);margin:6px 0}
.micstat{font-size:13px;color:#e8c6cc;display:flex;align-items:center;justify-content:center;gap:7px}
.meter{display:flex;gap:3px;justify-content:center;margin-top:12px;height:34px;align-items:flex-end}
.meter i{display:block;width:6px;border-radius:3px;background:#3a1017;height:10px;transition:height .12s}
.meter i.hot{background:linear-gradient(180deg,#ff6b7d,#c4092a);box-shadow:0 0 8px rgba(255,31,61,.7)}
/* eq */
.eqrow{display:flex;justify-content:space-between;align-items:flex-end;gap:6px;height:180px;padding-top:6px}
.eqc{display:flex;flex-direction:column;align-items:center;gap:6px;flex:1}
.eqc input[type=range]{
  writing-mode:vertical-lr;direction:rtl;width:16px;height:130px;flex:none;
  background:linear-gradient(0deg,#ff1f3d var(--p,50%),#3a1017 var(--p,50%));
}
.eqc .lbl{font-size:9.5px;color:#a6787f;text-align:center;line-height:1.1}
/* music */
.mrow{display:flex;gap:12px;align-items:center}
.cover{
  width:62px;height:62px;border-radius:8px;flex:0 0 62px;
  background:radial-gradient(circle at 50% 35%,#6a6a6a,#1a1a1a 70%),#111;
  border:1px solid #3a0a16;display:flex;align-items:center;justify-content:center;
  color:#ff2d4b;font-size:22px;
}
.minfo{flex:1;min-width:0}
.minfo .t{font-size:13.5px;font-weight:700;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.minfo .a{font-size:12px;color:#b98b95}
.prog{height:4px;background:#3a1017;border-radius:3px;margin-top:8px;overflow:hidden}
.prog i{display:block;height:100%;width:0%;background:linear-gradient(90deg,#ff2d4b,#ff8a9c);border-radius:3px;transition:width .3s linear}
.ptime{display:flex;justify-content:flex-end;font-size:10.5px;color:#a6787f;margin-top:3px}
.mctl{display:flex;gap:14px;justify-content:center;align-items:center;margin-top:10px;color:#e2c2c8;font-size:15px;cursor:pointer}
.mctl .play{
  width:38px;height:38px;border-radius:50%;border:2px solid var(--red);display:flex;align-items:center;justify-content:center;
  color:#fff;box-shadow:0 0 20px rgba(255,31,61,.5);
}
.mbtns{display:flex;flex-direction:column;gap:7px}
/* advanced */
.chk{display:flex;align-items:center;gap:9px;font-size:12.5px;color:#e2c2c8;margin:7px 0;cursor:pointer}
.box{width:15px;height:15px;border-radius:4px;border:1px solid #55101f;background:#1a0509;display:flex;align-items:center;justify-content:center;font-size:11px;color:#fff}
.box.on{background:linear-gradient(180deg,#ff2d4b,#a8041c);border-color:#ff5c72;box-shadow:0 0 12px rgba(255,31,61,.5)}
/* quick */
.qbtn{
  width:100%;justify-content:flex-start;margin-bottom:8px;
  background:linear-gradient(180deg,#1c0309,#100105);border:1px solid #3a0a16;
  color:#ffd7dd;font-family:inherit;font-size:12.5px;font-weight:700;padding:9px 11px;border-radius:8px;cursor:pointer;
  display:flex;align-items:center;gap:8px;transition:.16s
}
.qbtn:hover{border-color:var(--red);box-shadow:0 0 16px rgba(255,31,61,.22);color:#fff}
.qbtn .ic{color:var(--red)}
/* footer */
.foot{
  display:flex;align-items:center;gap:12px;padding:10px 20px;border-top:1px solid var(--line);
  background:linear-gradient(0deg,rgba(255,31,61,.07),transparent);font-size:12px;color:#c79aa3
}
.foot .mid{flex:1;text-align:center;font-family:'Orbitron',sans-serif;color:#ff2d4b;letter-spacing:3px;text-shadow:0 0 14px rgba(255,31,61,.7)}
.foot .by{font-family:'Orbitron',sans-serif;color:#ffd0d6;font-size:12px}
.msg{font-size:12px;color:#ffb3bf;margin-top:10px;min-height:16px;word-break:break-word}
.msg.ok{color:#43d17a}
.msg.err{color:#ff4d66}
@media(max-width:1080px){
  .grid{grid-template-columns:1fr 1fr}
  .span2{grid-column:span 2}
  .side{width:176px;flex:0 0 176px}
  .art{height:190px}
}
@media(max-width:760px){
  .app{flex-direction:column}
  .side{width:100%;flex:none;flex-direction:row;overflow-x:auto;gap:8px;padding:10px}
  .logo{margin:0 14px 0 0;flex:0 0 auto}
  .logo .blood{font-size:22px}
  .logo .loud{font-size:12px}
  .nav{flex-direction:row;margin:0}
  .navitem{white-space:nowrap;font-size:13px}
  .art{display:none}
  .grid{grid-template-columns:1fr}
  .span2,.span3{grid-column:span 1}
}
</style>
</head>
<body>
<div class="app">
  <aside class="side">
    <div class="logo">
      <span class="blood">BLOOD</span>
      <span class="loud">LOUD MIC</span>
      <small>v2.3.0</small>
    </div>
    <nav class="nav">
      <div class="navitem active" data-go="home"><span class="ic">&#8962;</span>Home</div>
      <div class="navitem" data-go="bots"><span class="ic">&#128246;</span>Multi-Bot</div>
      <div class="navitem" data-go="mic"><span class="ic">&#127908;</span>Live Mic</div>
      <div class="navitem" data-go="music"><span class="ic">&#9835;</span>Music Player</div>
      <div class="navitem" data-go="fx"><span class="ic">&#10022;</span>Voice Effects</div>
      <div class="navitem" data-go="eq"><span class="ic">&#9878;</span>Equalizer</div>
      <div class="navitem" data-go="adv"><span class="ic">&#9881;</span>Settings</div>
      <div class="navitem" data-go="about"><span class="ic">&#9432;</span>About</div>
    </nav>
    <div class="art"><div class="face"></div></div>
  </aside>

  <div class="main">
    <div class="topbar">
      <div class="eyebrow">&#128081; Luna<b>Lunyx</b>The Bench</div>
      <div class="spacer"></div>
      <div class="louder">Make it Louder...</div>
      <div class="bars" id="topbars"></div>
      <div class="winbtns"><span>&#8212;</span><span>&#9723;</span><span>&#10005;</span></div>
    </div>

    <div class="wrap">
      <div class="grid">

        <section class="card span2" id="sec-bots">
          <h3><span class="ic">&#128246;</span>Multi-Bot Control</h3>
          <div class="botrow">
            <div class="botcol"><label>Bot Token 1</label>
              <div class="pw"><input type="password" id="t1" placeholder="paste user token"><span class="eye" data-eye="t1">&#128065;</span></div></div>
            <div class="botcol"><label>Bot Token 2</label>
              <div class="pw"><input type="password" id="t2" placeholder="optional"><span class="eye" data-eye="t2">&#128065;</span></div></div>
            <div class="botcol"><label>Bot Token 3</label>
              <div class="pw"><input type="password" id="t3" placeholder="optional"><span class="eye" data-eye="t3">&#128065;</span></div></div>
            <div class="statuslist" id="statuses">
              <div class="stat"><span class="dot" id="d1"></span>Bot 1 &mdash; <span id="s1">Offline</span></div>
              <div class="stat"><span class="dot" id="d2"></span>Bot 2 &mdash; <span id="s2">Offline</span></div>
              <div class="stat"><span class="dot" id="d3"></span>Bot 3 &mdash; <span id="s3">Offline</span></div>
            </div>
          </div>
          <div class="row">
            <div class="field">
              <label>Voice Channel ID</label>
              <div class="inp"><span>#</span><input id="vcid" inputmode="numeric" placeholder="Enter VC ID..."></div>
            </div>
            <button class="btn primary" id="btnConnect">&#9654; Connect All</button>
            <button class="btn danger" id="btnLeave">&#9632; Leave All</button>
          </div>
          <div class="msg" id="msg"></div>
        </section>

        <section class="card" id="sec-mic">
          <h3><span class="ic">&#127908;</span>Live Mic</h3>
          <div class="switch" style="justify-content:flex-end">
            <span>On</span><div class="sw" id="swMic"><i></i></div>
          </div>
          <div class="micbox">
            <div class="micico">&#127908;</div>
            <div class="micstat"><span class="dot" id="micDot"></span><span id="micText">Mic Idle</span></div>
            <div class="meter" id="meter"></div>
          </div>
        </section>

        <section class="card span2" id="sec-fx">
          <h3><span class="ic">&#10022;</span>Voice Effects</h3>
          <div class="tabs">
            <div class="tab active">Basic</div><div class="tab">Advanced</div>
            <div class="tab">Audio FX</div><div class="tab">Presets</div>
            <div class="spacer" style="flex:1"></div>
            <div class="switch"><span>Enable Effects</span><div class="sw" id="swFx"><i></i></div></div>
          </div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px 22px">
            <div>
              <div class="sl"><span class="nm">Bass Boost</span><input type="range" data-fx="bass" min="0" max="24" value="12"><span class="val">+12 dB</span></div>
              <div class="sl"><span class="nm">Treble</span><input type="range" data-fx="treble" min="0" max="24" value="8"><span class="val">+8 dB</span></div>
              <div class="sl"><span class="nm">Volume</span><input type="range" data-fx="vol" min="0" max="200" value="100"><span class="val">100%</span></div>
              <div class="sl"><span class="nm">Pitch</span><input type="range" data-fx="pitch" min="-12" max="12" value="0"><span class="val">+0.0</span></div>
            </div>
            <div>
              <div class="sl"><span class="nm">Reverb</span><input type="range" data-fx="reverb" min="0" max="100" value="60"><span class="val">60%</span></div>
              <div class="sl"><span class="nm">Echo</span><input type="range" data-fx="echo" min="0" max="100" value="40"><span class="val">40%</span></div>
              <div class="sl"><span class="nm">Distortion</span><input type="range" data-fx="dist" min="0" max="100" value="25"><span class="val">25%</span></div>
              <div class="sl"><span class="nm">Stereo Width</span><input type="range" data-fx="stereo" min="0" max="200" value="120"><span class="val">120%</span></div>
            </div>
          </div>
        </section>

        <section class="card" id="sec-eq">
          <h3><span class="ic">&#9878;</span>Equalizer</h3>
          <div class="eqrow" id="eqrow"></div>
        </section>

        <section class="card span2" id="sec-music">
          <h3><span class="ic">&#9835;</span>Music Player</h3>
          <div class="mrow">
            <div class="cover">&#9835;</div>
            <div class="minfo">
              <div class="t" id="mtitle">No track loaded</div>
              <div class="a" id="martist">Load a file or YouTube URL</div>
              <div class="prog"><i id="mprog"></i></div>
              <div class="ptime" id="mtime">00:00 / 00:00</div>
            </div>
            <div class="mbtns">
              <button class="btn sm" id="btnFile">&#8681; Load File</button>
              <button class="btn sm" id="btnYT">&#9654; YouTube</button>
              <button class="btn sm" id="btnClear">&#10003; Clear</button>
            </div>
          </div>
          <div class="mctl">
            <span>&#8644;</span><span id="mPrev">&#9194;</span>
            <span class="play" id="mPlay">&#10074;&#10074;</span>
            <span id="mNext">&#9193;</span><span>&#8635;</span>
          </div>
        </section>

        <section class="card" id="sec-adv">
          <h3><span class="ic">&#9881;</span>Advanced Controls</h3>
          <div class="chk"><span class="box on" data-chk="gain">&#10003;</span>Auto Gain</div>
          <div class="chk"><span class="box on" data-chk="noise">&#10003;</span>Noise Suppression</div>
          <div class="chk"><span class="box on" data-chk="comp">&#10003;</span
