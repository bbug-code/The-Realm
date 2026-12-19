const fs=require('node:fs');
const bundle=require('esbuild').buildSync({
 entryPoints:['tools/durgan-viewer.js'],bundle:true,write:false,minify:true,
 nodePaths:process.env.NODE_PATH?[process.env.NODE_PATH]:[]
}).outputFiles[0].text;
const data=fs.readFileSync('game/characters/durgan/durgan.glb').toString('base64');
const license=fs.readFileSync(require('node:path').resolve(require.resolve('three'),'../../LICENSE'),'utf8');
fs.writeFileSync('source-art/characters/Durgan.html',`<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Durgan · Vaelgard</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:radial-gradient(ellipse at 50% 42%,#85918a,#45585a 56%,#1d3035);color:#ffe7bd}
canvas{display:block;touch-action:none}
nav,footer{position:fixed;display:flex;gap:3px;left:50%;transform:translateX(-50%);z-index:1;background:#0e2025e6;border:1px solid #d2b17572;border-radius:6px;padding:3px}
nav{top:10px}footer{bottom:10px}
button{color:inherit;border:none;background:transparent;padding:7px clamp(6px,2vw,16px);font:15px Georgia;cursor:pointer;border-radius:3px}
button:hover,button:focus-visible{background:#ffffff20}
button[aria-pressed=true]{background:#edca8f;color:#13252b}
#status{position:absolute;top:45%;width:100%;text-align:center}
</style>
<nav aria-label="Motion"><button>Idle</button><button>Walk</button><button>Run</button><button id="toggle">Pause</button></nav>
<footer aria-label="Camera"><button id="front">Front</button><button id="side">Side</button><button id="back">Back</button><button id="face">Portrait</button></footer>
<div id="status" role="status">Loading Durgan…</div>
<script>window.asset='${data}';${bundle.replaceAll('</script','<\\/script')}</script><!--${license}--></html>`);
