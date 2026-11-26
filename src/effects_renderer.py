"""
Effects Renderer for AI Agriculture Platform
Encapsulates and adapts the 3 user-provided interactive visual experiences:
1. 3D Globe with Location Pointer & Agronomic Soil Geography (Three.js)
2. Animated Lamp Login with Pull-Cord Physics & Fireflies (Krishi Seva Portal)
3. Interactive Day / Night Photoperiod Switcher (Diurnal Soil & Crop Uptake)
"""

import os
import base64

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets", "effects")

def get_3d_globe_html(height=580):
    """
    Renders an interactive 3D Earth using Three.js with custom GLSL shaders,
    click-to-pin coordinate detection, and agricultural soil/fertilizer diagnostics.
    """
    html_code = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <style>
    * { box-sizing: border-box; }
    body {
        padding: 0;
        margin: 0;
        overflow: hidden;
        background: radial-gradient(circle at center, #0f2027, #203a43, #2c5364);
        color: white;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    .page {
        width: 100%;
        height: 100vh;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        position: relative;
    }
    .hud-header {
        position: absolute;
        top: 15px;
        left: 20px;
        z-index: 10;
        background: rgba(15, 32, 39, 0.75);
        backdrop-filter: blur(8px);
        padding: 10px 18px;
        border-radius: 8px;
        border: 1px solid rgba(76, 175, 80, 0.4);
    }
    .hud-header h3 {
        margin: 0;
        font-size: 16px;
        color: #81c784;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .hud-header p {
        margin: 4px 0 0 0;
        font-size: 12px;
        color: #cfd8dc;
    }
    .title {
        position: absolute;
        bottom: 20px;
        left: 0;
        width: 100%;
        text-align: center;
        font-size: 13px;
        color: #a5d6a7;
        letter-spacing: 0.5px;
        pointer-events: none;
        z-index: 10;
    }
    .globe-wrapper {
        position: relative;
        display: flex;
        justify-content: center;
        align-items: center;
    }
    #globe-3d, #globe-2d-overlay, #globe-popup-overlay, .globe-popup {
        display: block;
        position: absolute;
    }
    #globe-2d-overlay, #globe-popup-overlay {
        pointer-events: none;
    }
    .globe-popup {
        top: 0;
        left: 0;
        background: rgba(255, 255, 255, 0.96);
        color: #1b5e20;
        padding: 12px 16px;
        font-size: 12px;
        line-height: 1.4;
        border-radius: 8px;
        border-left: 4px solid #2e7d32;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
        max-width: 280px;
        opacity: 0;
    }
    .globe-popup strong {
        color: #004d40;
        font-size: 13px;
    }
    .badge-tag {
        display: inline-block;
        background: #e8f5e9;
        color: #2e7d32;
        padding: 2px 6px;
        border-radius: 4px;
        font-weight: 600;
        margin-top: 4px;
    }
  </style>
</head>
<body>
  <div class="page">
    <div class="hud-header">
        <h3>🌍 3D Global Soil & Agro-Climate Explorer</h3>
        <p>Rotate the globe & click anywhere on Earth to inspect regional soil types & fertilizer strategies.</p>
    </div>
    <div class="title">🖱️ Drag to rotate globe | Click anywhere to drop an agro-sensor pin</div>
    <div class="globe-wrapper">
        <canvas id="globe-3d"></canvas>
        <canvas id="globe-2d-overlay"></canvas>
        <div id="globe-popup-overlay">
            <div class="globe-popup"></div>
        </div>
    </div>
  </div>

  <script type="x-shader/x-fragment" id="fragment-shader-map">
    uniform sampler2D u_map_tex;
    varying float vOpacity;
    varying vec2 vUv;
    void main() {
        vec3 color = texture2D(u_map_tex, vUv).rgb;
        color -= .2 * length(gl_PointCoord.xy - vec2(.5));
        float dot = 1. - smoothstep(.38, .4, length(gl_PointCoord.xy - vec2(.5)));
        if (dot < 0.5) discard;
        gl_FragColor = vec4(color, dot * vOpacity);
    }
  </script>

  <script type="x-shader/x-vertex" id="vertex-shader-map">
    uniform sampler2D u_map_tex;
    uniform float u_dot_size;
    uniform float u_time_since_click;
    uniform vec3 u_pointer;
    #define PI 3.14159265359
    varying float vOpacity;
    varying vec2 vUv;
    void main() {
        vUv = uv;
        float visibility = step(.2, texture2D(u_map_tex, uv).r);
        gl_PointSize = visibility * u_dot_size;
        vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
        vOpacity = (1. / length(mvPosition.xyz) - .7);
        vOpacity = clamp(vOpacity, .03, 1.);
        float t = u_time_since_click - .1;
        t = max(0., t);
        float max_amp = .15;
        float dist = 1. - .5 * length(position - u_pointer);
        float damping = 1. / (1. + 20. * t);
        float delta = max_amp * damping * sin(5. * t * (1. + 2. * dist) - PI);
        delta *= 1. - smoothstep(.8, 1., dist);
        vec3 pos = position;
        pos *= (1. + delta);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.);
    }
  </script>

  <script src="https://unpkg.com/gsap@3/dist/gsap.min.js"></script>
  <script type="module">
    import * as THREE from "https://esm.sh/three@0.133.1/build/three.module";
    import {OrbitControls} from "https://esm.sh/three@0.133.1/examples/jsm/controls/OrbitControls";

    const containerEl = document.querySelector(".globe-wrapper");
    const canvas3D = containerEl.querySelector("#globe-3d");
    const canvas2D = containerEl.querySelector("#globe-2d-overlay");
    const popupEl = containerEl.querySelector(".globe-popup");

    let renderer, scene, camera, rayCaster, controls;
    let overlayCtx = canvas2D.getContext("2d");
    let coordinates2D = [0, 0];
    let pointerPos;
    let clock, mouse, pointer, globe, globeMesh;
    let popupVisible = false;
    let earthTexture, mapMaterial;
    let popupOpenTl, popupCloseTl;
    let dragged = false;

    initScene();
    window.addEventListener("resize", updateSize);

    function initScene() {
        renderer = new THREE.WebGLRenderer({canvas: canvas3D, alpha: true});
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

        scene = new THREE.Scene();
        camera = new THREE.OrthographicCamera(-1.1, 1.1, 1.1, -1.1, 0, 3);
        camera.position.z = 1.1;

        rayCaster = new THREE.Raycaster();
        rayCaster.far = 1.15;
        mouse = new THREE.Vector2(-1, -1);
        clock = new THREE.Clock();

        createOrbitControls();

        new THREE.TextureLoader().load(
            "https://ksenia-k.com/img/earth-map-colored.png",
            (mapTex) => {
                earthTexture = mapTex;
                earthTexture.repeat.set(1, 1);
                createGlobe();
                createPointer();
                createPopupTimelines();
                addCanvasEvents();
                updateSize();
                render();
            }
        );
    }

    function createOrbitControls() {
        controls = new OrbitControls(camera, canvas3D);
        controls.enablePan = false;
        controls.enableZoom = false;
        controls.enableDamping = true;
        controls.minPolarAngle = .4 * Math.PI;
        controls.maxPolarAngle = .6 * Math.PI;
        controls.autoRotate = true;
        controls.autoRotateSpeed = 0.8;

        let timestamp;
        controls.addEventListener("start", () => { timestamp = Date.now(); });
        controls.addEventListener("end", () => { dragged = (Date.now() - timestamp) > 300; });
    }

    function createGlobe() {
        const globeGeometry = new THREE.IcosahedronGeometry(1, 24);
        mapMaterial = new THREE.ShaderMaterial({
            vertexShader: document.getElementById("vertex-shader-map").textContent,
            fragmentShader: document.getElementById("fragment-shader-map").textContent,
            uniforms: {
                u_map_tex: {type: "t", value: earthTexture},
                u_dot_size: {type: "f", value: 0},
                u_pointer: {type: "v3", value: new THREE.Vector3(.0, .0, 1.)},
                u_time_since_click: {value: 0},
            },
            transparent: true
        });

        globe = new THREE.Points(globeGeometry, mapMaterial);
        scene.add(globe);

        globeMesh = new THREE.Mesh(globeGeometry, new THREE.MeshBasicMaterial({
            color: 0x1b5e20,
            transparent: true,
            opacity: 0.12
        }));
        scene.add(globeMesh);
    }

    function createPointer() {
        const geometry = new THREE.SphereGeometry(.045, 16, 16);
        const material = new THREE.MeshBasicMaterial({
            color: 0x4caf50,
            transparent: true,
            opacity: 0
        });
        pointer = new THREE.Mesh(geometry, material);
        scene.add(pointer);
    }

    function getAgroInfo(lat, lng) {
        // Agro-geographic classification heuristic
        let soil = "Alluvial Loam";
        let crop = "Wheat & Maize";
        let fert = "NPK 17-17-17 & Urea";
        let region = "Temperate Plain";

        if (lat >= 8 && lat <= 35 && lng >= 68 && lng <= 97) {
            // India / South Asia
            if (lat >= 24) {
                region = "Indo-Gangetic Basin (North India)";
                soil = "Alluvial / Loamy Soil";
                crop = "Wheat, Paddy, Mustard";
                fert = "Urea (46% N) + DAP for basal";
            } else if (lng <= 77) {
                region = "Deccan Trap (Central / Western India)";
                soil = "Regur Black Cotton Soil";
                crop = "Cotton, Sugarcane, Soybean";
                fert = "10-26-26 + Biofertilizers";
            } else {
                region = "Coromandel / Deccan South";
                soil = "Red Laterite & Coastal Delta Clay";
                crop = "Paddy, Groundnut, Pulses";
                fert = "DAP + MOP + Micronutrient zinc";
            }
        } else if (lat >= 30 && lat <= 50 && lng >= -105 && lng <= -80) {
            region = "North American Corn Belt";
            soil = "Prairie Mollisols (High Organic Matter)";
            crop = "Corn (Maize) & Soybean";
            fert = "Anhydrous Ammonia + 28-28-0";
        } else if (lat >= -35 && lat <= -20 && lng >= -65 && lng <= -50) {
            region = "South American Pampas";
            soil = "Deep Humus Loam";
            crop = "Soybean & Wheat";
            fert = "Superphosphate + Rhizobium";
        } else if (lat >= 36 && lat <= 60 && lng >= 5 && lng <= 50) {
            region = "European Chernozem Zone";
            soil = "Black Chernozem Soil";
            crop = "Barley, Rye, Sunflower";
            fert = "Balanced Complex 20-20-0";
        } else if (lat >= -5 && lat <= 20 && lng >= 10 && lng <= 45) {
            region = "Sub-Saharan Agro-Zone";
            soil = "Weathered Ferralsols & Arenosols";
            crop = "Sorghum, Millets, Cassava";
            fert = "Phosphorus Solubilizing Bio-fertilizer";
        } else if (lat < -45 || lat > 65) {
            region = "Polar / Sub-Arctic Tundra";
            soil = "Permafrost / Gelisols";
            crop = "Non-cultivable Tundra";
            fert = "Not Applicable";
        } else {
            region = "Global Agricultural Zone";
            soil = "Mixed Arable Soil";
            crop = "Cereals & Forage";
            fert = "Balanced NPK 17-17-17";
        }

        const latStr = `${Math.abs(lat).toFixed(2)}° ${lat >= 0 ? 'N' : 'S'}`;
        const lngStr = `${Math.abs(lng).toFixed(2)}° ${lng >= 0 ? 'E' : 'W'}`;

        return `
            <strong>📍 ${region}</strong><br/>
            <span style="color:#666; font-size:11px;">${latStr}, ${lngStr}</span><br/>
            <span class="badge-tag">Soil: ${soil}</span><br/>
            🌱 <b>Major Crops:</b> ${crop}<br/>
            🧪 <b>Optimal Fertilizer:</b> ${fert}
        `;
    }

    function addCanvasEvents() {
        containerEl.addEventListener("mousemove", (e) => {
            updateMousePosition(e.clientX, e.clientY);
        });

        containerEl.addEventListener("click", (e) => {
            if (!dragged) {
                updateMousePosition(
                    e.targetTouches ? e.targetTouches[0].pageX : e.clientX,
                    e.targetTouches ? e.targetTouches[0].pageY : e.clientY,
                );

                const res = checkIntersects();
                if (res.length) {
                    pointerPos = res[0].face.normal.clone();
                    pointer.position.set(res[0].face.normal.x, res[0].face.normal.y, res[0].face.normal.z);
                    mapMaterial.uniforms.u_pointer.value = res[0].face.normal;

                    const pos = pointer.position;
                    const lat = 90 - Math.acos(pos.y) * 180 / Math.PI;
                    const lng = (270 + Math.atan2(pos.x, pos.z) * 180 / Math.PI) % 360 - 180;

                    popupEl.innerHTML = getAgroInfo(lat, lng);
                    showPopupAnimation(true);
                    clock.start();
                }
            }
        });

        function updateMousePosition(eX, eY) {
            mouse.x = (eX - containerEl.offsetLeft) / containerEl.offsetWidth * 2 - 1;
            mouse.y = -((eY - containerEl.offsetTop) / containerEl.offsetHeight) * 2 + 1;
        }
    }

    function checkIntersects() {
        rayCaster.setFromCamera(mouse, camera);
        const intersects = rayCaster.intersectObject(globeMesh);
        document.body.style.cursor = intersects.length ? "pointer" : "auto";
        return intersects;
    }

    function updateOverlayGraphic() {
        let activePointPosition = pointer.position.clone();
        activePointPosition.applyMatrix4(globe.matrixWorld);
        const projected = activePointPosition.clone();
        projected.project(camera);
        coordinates2D[0] = (projected.x + 1) * containerEl.offsetWidth * .5;
        coordinates2D[1] = (1 - projected.y) * containerEl.offsetHeight * .5;

        const matrixWorldInverse = controls.object.matrixWorldInverse;
        activePointPosition.applyMatrix4(matrixWorldInverse);

        if (activePointPosition.z > -1) {
            if (!popupVisible) {
                popupVisible = true;
                showPopupAnimation(false);
            }
            let popupX = coordinates2D[0] - (projected.x * containerEl.offsetWidth * .3);
            let popupY = coordinates2D[1] + (projected.y > .6 ? 20 : -20);

            gsap.set(popupEl, {
                x: popupX,
                y: popupY,
                xPercent: -35,
                yPercent: projected.y > .6 ? 0 : -100
            });

            drawPopupConnector(coordinates2D[0], coordinates2D[1], popupX, popupY);
        } else {
            if (popupVisible) {
                popupOpenTl.pause(0);
                popupCloseTl.play(0);
            }
            popupVisible = false;
        }
    }

    function drawPopupConnector(startX, startY, endX, endY) {
        overlayCtx.strokeStyle = "#4caf50";
        overlayCtx.lineWidth = 2.5;
        overlayCtx.lineCap = "round";
        overlayCtx.clearRect(0, 0, containerEl.offsetWidth, containerEl.offsetHeight);
        overlayCtx.beginPath();
        overlayCtx.moveTo(startX, startY);
        overlayCtx.lineTo(endX, endY);
        overlayCtx.stroke();
    }

    function createPopupTimelines() {
        popupOpenTl = gsap.timeline({paused: true})
            .to(pointer.material, {duration: .2, opacity: 1}, 0)
            .fromTo(canvas2D, {opacity: 0}, {duration: .3, opacity: 1}, .15)
            .fromTo(popupEl, {opacity: 0, scale: .9}, {duration: .1, opacity: 1, scale: 1}, .25);

        popupCloseTl = gsap.timeline({paused: true})
            .to(pointer.material, {duration: .3, opacity: .2}, 0)
            .to(canvas2D, {duration: .3, opacity: 0}, 0)
            .to(popupEl, {duration: 0.3, opacity: 0, scale: 0.9}, 0);
    }

    function showPopupAnimation(lifted) {
        if (lifted) {
            let positionLifted = pointer.position.clone().multiplyScalar(1.25);
            gsap.from(pointer.position, {
                duration: .25,
                x: positionLifted.x,
                y: positionLifted.y,
                z: positionLifted.z,
                ease: "power3.out"
            });
        }
        popupCloseTl.pause(0);
        popupOpenTl.play(0);
    }

    function render() {
        mapMaterial.uniforms.u_time_since_click.value = clock.getElapsedTime();
        checkIntersects();
        if (pointer) updateOverlayGraphic();
        controls.update();
        renderer.render(scene, camera);
        requestAnimationFrame(render);
    }

    function updateSize() {
        const minSide = Math.min(window.innerWidth * 0.9, window.innerHeight * 0.85, 520);
        containerEl.style.width = minSide + "px";
        containerEl.style.height = minSide + "px";
        renderer.setSize(minSide, minSide);
        canvas2D.width = canvas2D.height = minSide;
        mapMaterial.uniforms.u_dot_size.value = .038 * minSide;
    }
  </script>
</body>
</html>
    """
    return html_code

def get_lamp_login_html(height=650):
    """
    Renders the interactive animated lamp login portal.
    Features natural pull-string physics, cone of light beam, floating fireflies,
    and a custom glassmorphism Krishi Seva & Agri-AI login portal.
    """
    html_code = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    :root {
      font-family: 'Outfit', sans-serif;
      color: #fff;
      background: #050505;
    }
    html, body { width: 100%; height: 100%; overflow: hidden; background: #050505; }
    .room {
      position: relative;
      width: 100vw;
      height: 100vh;
      min-height: 520px;
      display: flex;
      overflow: hidden;
      background: #040906;
      transition: background-color .8s ease;
    }
    .room.on {
      background: #0a1f11;
    }
    .room-light {
      position: absolute;
      inset: 0;
      pointer-events: none;
      background: radial-gradient(circle at 25% 40%, rgba(129,199,132,0.25), transparent 70%);
      opacity: 0;
      transition: opacity .8s ease;
    }
    .room.on .room-light { opacity: 1; }
    .fireflies {
      position: absolute;
      inset: 0;
      pointer-events: none;
      z-index: 5;
    }
    .firefly {
      position: absolute;
      width: 5px;
      height: 5px;
      border-radius: 50%;
      background: #a5d6a7;
      box-shadow: 0 0 10px #81c784;
      animation: floatFirefly 4s ease-in-out infinite alternate;
    }
    @keyframes floatFirefly {
      from { transform: translateY(0px) translateX(0px); opacity: 0.3; }
      to { transform: translateY(-30px) translateX(20px); opacity: 0.9; }
    }
    .lamp-side {
      width: 45%;
      height: 100%;
      display: flex;
      justify-content: center;
      align-items: center;
      position: relative;
    }
    .lamp-container {
      position: relative;
      width: 220px;
      height: 420px;
    }
    .lamp-glow {
      position: absolute;
      top: 50px;
      left: 30px;
      width: 160px;
      height: 160px;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(165,214,167,0.85) 0%, rgba(76,175,80,0) 70%);
      opacity: 0;
      filter: blur(20px);
      transition: opacity .6s ease;
    }
    .room.on .lamp-glow { opacity: 1; }
    .lamp-head {
      position: absolute;
      top: 60px;
      left: 45px;
      width: 130px;
      height: 70px;
      background: linear-gradient(135deg, #2e7d32, #1b5e20);
      clip-path: polygon(25% 0%, 75% 0%, 100% 100%, 0% 100%);
      border-radius: 6px 6px 0 0;
      box-shadow: 0 4px 10px rgba(0,0,0,0.5);
      z-index: 3;
    }
    .light-beam {
      position: absolute;
      top: 130px;
      left: 10px;
      width: 200px;
      height: 250px;
      background: linear-gradient(to bottom, rgba(165,214,167,0.45), rgba(76,175,80,0.03));
      clip-path: polygon(30% 0%, 70% 0%, 100% 100%, 0% 100%);
      opacity: 0;
      transition: opacity .7s ease;
      pointer-events: none;
      z-index: 2;
    }
    .room.on .light-beam { opacity: 1; }
    .lamp-stem {
      position: absolute;
      top: 130px;
      left: 106px;
      width: 8px;
      height: 230px;
      background: #81c784;
      border-radius: 4px;
      z-index: 1;
    }
    .lamp-base {
      position: absolute;
      bottom: 50px;
      left: 55px;
      width: 110px;
      height: 18px;
      background: #1b5e20;
      border-radius: 10px 10px 0 0;
      box-shadow: 0 6px 12px rgba(0,0,0,0.6);
      z-index: 2;
    }
    .desk-surface {
      position: absolute;
      bottom: 0;
      left: 0;
      width: 100%;
      height: 52px;
      background: #0f1c13;
      border-top: 2px solid #2e7d32;
    }
    .string-svg {
      position: absolute;
      top: 130px;
      left: 140px;
      width: 40px;
      height: 120px;
      overflow: visible;
      z-index: 4;
      pointer-events: none;
    }
    .string-svg path {
      stroke: #a5d6a7;
      stroke-width: 2;
      fill: none;
    }
    .string-handle {
      position: absolute;
      top: 210px;
      left: 134px;
      width: 14px;
      height: 22px;
      background: #c8e6c9;
      border: 1px solid #4caf50;
      border-radius: 7px;
      cursor: grab;
      z-index: 10;
      box-shadow: 0 0 8px rgba(129,199,132,0.8);
      transition: transform .1s;
    }
    .string-handle:active { cursor: grabbing; transform: scale(1.1); }
    .pull-hint {
      position: absolute;
      top: 245px;
      left: 95px;
      font-size: 11px;
      color: #81c784;
      background: rgba(0,0,0,0.6);
      padding: 3px 8px;
      border-radius: 10px;
      border: 1px dashed #4caf50;
      pointer-events: none;
      animation: pulse 2s infinite;
    }
    @keyframes pulse { 0% { opacity: 0.5; } 50% { opacity: 1; } 100% { opacity: 0.5; } }
    .login-side {
      width: 55%;
      height: 100%;
      display: flex;
      justify-content: center;
      align-items: center;
      padding-right: 40px;
      z-index: 6;
    }
    .login-card {
      width: 100%;
      max-width: 380px;
      background: rgba(20, 40, 25, 0.45);
      border: 1px solid rgba(129, 199, 132, 0.3);
      backdrop-filter: blur(14px);
      border-radius: 16px;
      padding: 30px;
      box-shadow: 0 10px 40px rgba(0,0,0,0.5);
      opacity: 0.4;
      transform: scale(0.97);
      transition: opacity .7s ease, transform .7s ease, box-shadow .7s ease;
    }
    .room.on .login-card {
      opacity: 1;
      transform: scale(1);
      box-shadow: 0 12px 48px rgba(76,175,80,0.25);
      border-color: rgba(129,199,132,0.7);
    }
    .login-heading h2 {
      font-size: 22px;
      color: #a5d6a7;
      margin-bottom: 6px;
    }
    .login-heading p {
      font-size: 13px;
      color: #c8e6c9;
      margin-bottom: 20px;
    }
    .input-wrap {
      display: block;
      margin-bottom: 14px;
    }
    .input-wrap input, .input-wrap select {
      width: 100%;
      padding: 12px 14px;
      background: rgba(10, 25, 15, 0.6);
      border: 1px solid rgba(129, 199, 132, 0.3);
      border-radius: 8px;
      color: #fff;
      font-size: 13px;
      outline: none;
      transition: border-color .3s;
    }
    .input-wrap input:focus, .input-wrap select:focus {
      border-color: #81c784;
      box-shadow: 0 0 8px rgba(129,199,132,0.4);
    }
    .sign-in {
      width: 100%;
      padding: 12px;
      background: linear-gradient(135deg, #388e3c, #1b5e20);
      border: none;
      border-radius: 8px;
      color: #fff;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      margin-top: 10px;
      box-shadow: 0 4px 15px rgba(46,125,50,0.4);
      transition: transform .2s, background .3s;
    }
    .sign-in:hover {
      background: linear-gradient(135deg, #43a047, #2e7d32);
      transform: translateY(-2px);
    }
    .auth-status {
      margin-top: 12px;
      font-size: 12px;
      text-align: center;
      color: #a5d6a7;
    }
  </style>
</head>
<body>
  <main class="room on" id="room">
    <div class="room-light"></div>
    <div class="fireflies" id="fireflies"></div>

    <section class="lamp-side">
      <div class="lamp-container" id="lampContainer">
        <div class="lamp-glow"></div>
        <div class="lamp-head"></div>
        <div class="light-beam"></div>
        <div class="lamp-stem"></div>
        <div class="lamp-base"></div>
        <div class="desk-surface"></div>

        <svg class="string-svg" aria-hidden="true">
          <path id="stringPath" d="M 0 0 L 0 80"></path>
        </svg>

        <div class="string-handle" id="stringHandle"></div>
        <div class="pull-hint" id="pullHint">↕ Pull Cord to Toggle</div>
      </div>
    </section>

    <section class="login-side">
      <form class="login-card" id="loginForm" onsubmit="handleLogin(event)">
        <div class="login-heading">
          <h2>🌾 Krishi Seva Agri-Portal</h2>
          <p>Sign in to sync your farm soil cards & IoT telemetry</p>
        </div>

        <div class="input-wrap">
          <input type="text" id="farmerName" placeholder="Farmer / Agronomist Name" value="Ramesh Kumar (Farmer)">
        </div>

        <div class="input-wrap">
          <input type="text" id="kisanId" placeholder="Kisan ID / Soil Health Card No." value="SHC-TN-2026-8941">
        </div>

        <div class="input-wrap">
          <select id="userRole">
            <option value="farmer">Role: Smallholder Farmer / Cultivator</option>
            <option value="agronomist">Role: KVK Agricultural Extension Officer</option>
            <option value="researcher">Role: Agricultural Scientist / Researcher</option>
          </select>
        </div>

        <button class="sign-in" type="submit">🚀 Access Precision Farming Dashboard</button>
        <div class="auth-status" id="authStatus">💡 Lamp illumination active. System authenticated.</div>
      </form>
    </section>
  </main>

  <script>
    const room = document.getElementById('room');
    const handle = document.getElementById('stringHandle');
    const path = document.getElementById('stringPath');
    const fireflies = document.getElementById('fireflies');
    const authStatus = document.getElementById('authStatus');

    let isOn = true;
    let dragging = false;
    let startY = 0;

    createFireflies();

    function setLamp(on) {
      isOn = on;
      room.classList.toggle('on', isOn);
      if (isOn) {
        createFireflies();
        authStatus.innerText = "💡 Lamp illumination active. Precision console unlocked.";
      } else {
        fireflies.innerHTML = '';
        authStatus.innerText = "🌙 Night mode standby. Pull cord to illuminate desk.";
      }
    }

    function createFireflies() {
      fireflies.innerHTML = '';
      for (let i = 0; i < 18; i++) {
        const dot = document.createElement('div');
        dot.className = 'firefly';
        dot.style.left = (Math.random() * 100) + '%';
        dot.style.top = (Math.random() * 100) + '%';
        dot.style.animationDelay = (Math.random() * 3) + 's';
        fireflies.appendChild(dot);
      }
    }

    handle.addEventListener('mousedown', (e) => {
      dragging = true;
      startY = e.clientY;
      e.preventDefault();
    });

    window.addEventListener('mousemove', (e) => {
      if (!dragging) return;
      const dy = Math.max(0, Math.min(e.clientY - startY, 70));
      path.setAttribute('d', `M 0 0 L 0 ${80 + dy}`);
      handle.style.top = (210 + dy) + 'px';
    });

    window.addEventListener('mouseup', () => {
      if (!dragging) return;
      dragging = false;
      path.setAttribute('d', 'M 0 0 L 0 80');
      handle.style.top = '210px';
      setLamp(!isOn);
    });

    // Touch support for mobile/tablets
    handle.addEventListener('touchstart', (e) => {
      dragging = true;
      startY = e.touches[0].clientY;
    });

    window.addEventListener('touchmove', (e) => {
      if (!dragging) return;
      const dy = Math.max(0, Math.min(e.touches[0].clientY - startY, 70));
      path.setAttribute('d', `M 0 0 L 0 ${80 + dy}`);
      handle.style.top = (210 + dy) + 'px';
    });

    window.addEventListener('touchend', () => {
      if (!dragging) return;
      dragging = false;
      path.setAttribute('d', 'M 0 0 L 0 80');
      handle.style.top = '210px';
      setLamp(!isOn);
    });

    function handleLogin(e) {
      e.preventDefault();
      const name = document.getElementById('farmerName').value;
      authStatus.innerHTML = `✅ <strong>Welcome ${name}!</strong> Connected to Krishi Vigyan Kendra Cloud.`;
    }
  </script>
</body>
</html>
    """
    return html_code

def get_day_night_toggle_html(height=520):
    """
    Renders the interactive Day/Night photoperiod toggle switch with flying birds,
    sun, moon, shooting stars, and diurnal crop transpiration & nutrient cycle diagnostics.
    """
    html_code = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <style>
    * { box-sizing: border-box; }
    html, body {
      height: 100%;
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      overflow: hidden;
      background: radial-gradient(120% 90% at 50% 30%, #43a047 0%, #1b5e20 70%);
      transition: background 0.8s ease;
      color: #fff;
    }
    body.night {
      background: radial-gradient(120% 90% at 50% 30%, #1e3c72 0%, #0a1128 70%);
    }
    .stage {
      position: relative;
      width: 100vw;
      height: 100vh;
      display: flex;
      flex-direction: column;
      justify-content: center;
      align-items: center;
      overflow: hidden;
    }
    .page-stars span {
      position: absolute;
      width: 2px;
      height: 2px;
      background: #fff;
      border-radius: 50%;
      opacity: 0;
      transition: opacity 0.8s ease;
    }
    body.night .page-stars span {
      opacity: 0.85;
      animation: twinkle 2s infinite alternate;
    }
    @keyframes twinkle {
      0% { transform: scale(0.8); opacity: 0.3; }
      100% { transform: scale(1.4); opacity: 1; }
    }
    .scene {
      display: flex;
      flex-direction: column;
      align-items: center;
      z-index: 5;
    }
    .label {
      font-size: 20px;
      font-weight: 700;
      margin-bottom: 20px;
      letter-spacing: 0.5px;
      text-shadow: 0 2px 4px rgba(0,0,0,0.4);
    }
    .switch {
      position: relative;
      width: 180px;
      height: 80px;
      background: #81c784;
      border: 3px solid #c8e6c9;
      border-radius: 40px;
      cursor: pointer;
      box-shadow: 0 8px 24px rgba(0,0,0,0.3);
      transition: background 0.6s ease, border-color 0.6s ease;
      outline: none;
      overflow: hidden;
    }
    .switch.night {
      background: #1a237e;
      border-color: #7986cb;
    }
    .knob {
      position: absolute;
      top: 6px;
      left: 6px;
      width: 62px;
      height: 62px;
      background: #ffd54f;
      border-radius: 50%;
      box-shadow: 0 0 16px rgba(255, 213, 79, 0.9);
      transition: transform 0.6s cubic-bezier(0.68, -0.55, 0.27, 1.55), background 0.6s ease;
      z-index: 4;
    }
    .switch.night .knob {
      transform: translateX(100px);
      background: #e0e0e0;
      box-shadow: 0 0 16px rgba(255, 255, 255, 0.9);
    }
    .sun-rays {
      position: absolute;
      inset: 0;
      border-radius: 50%;
      background: radial-gradient(circle, #fff 20%, transparent 70%);
      opacity: 0.6;
    }
    .birds {
      position: absolute;
      top: 15px;
      right: 25px;
      display: flex;
      gap: 6px;
      transition: opacity 0.5s ease, transform 0.5s ease;
    }
    .switch.night .birds {
      opacity: 0;
      transform: translateY(-20px);
    }
    .bird { width: 14px; height: 8px; fill: #fff; }
    .stars-track {
      position: absolute;
      inset: 0;
      opacity: 0;
      transition: opacity 0.6s ease;
    }
    .switch.night .stars-track { opacity: 1; }
    .stars-track span {
      position: absolute;
      width: 2px;
      height: 2px;
      background: #fff;
      border-radius: 50%;
    }
    .info-card {
      margin-top: 35px;
      background: rgba(255, 255, 255, 0.15);
      backdrop-filter: blur(10px);
      border: 1px solid rgba(255, 255, 255, 0.3);
      border-radius: 12px;
      padding: 16px 24px;
      max-width: 500px;
      text-align: center;
      box-shadow: 0 8px 30px rgba(0,0,0,0.25);
    }
    .info-card h4 { margin: 0 0 6px 0; font-size: 16px; }
    .info-card p { margin: 0; font-size: 13px; line-height: 1.5; color: #f1f8e9; }
  </style>
</head>
<body>
  <div class="stage" id="stage">
    <div class="page-stars" id="pageStars"></div>

    <div class="scene">
      <div class="label" id="modeLabel">☀️ Day Mode: Active Crop Photosynthesis & Transpiration</div>

      <button class="switch" id="switchBtn" aria-label="Toggle photoperiod">
        <div class="stars-track" id="starsTrack"></div>
        <div class="birds">
          <svg class="bird" viewBox="0 0 14 8"><path d="M0 6 Q7 -2 14 6 Q7 3 0 6Z"/></svg>
          <svg class="bird" viewBox="0 0 14 8"><path d="M0 6 Q7 -2 14 6 Q7 3 0 6Z"/></svg>
        </div>
        <div class="knob"><div class="sun-rays"></div></div>
      </button>

      <div class="info-card" id="infoCard">
        <h4>🌿 Diurnal Agro-Physiological Status: <strong>DAYTIME UPTAKE</strong></h4>
        <p>Solar radiation opens foliar stomata, accelerating transpiration pull. Root xylem drives rapid Nitrogen ($NO_3^-$) uptake. Optimum window for basal application & field irrigation.</p>
      </div>
    </div>
  </div>

  <script>
    const btn = document.getElementById('switchBtn');
    const label = document.getElementById('modeLabel');
    const infoCard = document.getElementById('infoCard');
    const pageStars = document.getElementById('pageStars');
    const starsTrack = document.getElementById('starsTrack');
    let isNight = false;

    // Generate stars
    for (let i = 0; i < 40; i++) {
      const s = document.createElement('span');
      s.style.left = (Math.random() * 100) + '%';
      s.style.top = (Math.random() * 100) + '%';
      s.style.animationDelay = (Math.random() * 2) + 's';
      pageStars.appendChild(s);
    }
    for (let i = 0; i < 12; i++) {
      const s = document.createElement('span');
      s.style.left = (Math.random() * 80 + 10) + '%';
      s.style.top = (Math.random() * 70 + 15) + '%';
      starsTrack.appendChild(s);
    }

    btn.addEventListener('click', () => {
      isNight = !isNight;
      document.body.classList.toggle('night', isNight);
      btn.classList.toggle('night', isNight);

      if (isNight) {
        label.innerText = "🌙 Night Mode: Stomatal Closure & Mycorrhizal Root Assimilation";
        infoCard.innerHTML = `
          <h4>🌾 Diurnal Agro-Physiological Status: <strong>NOCTURNAL RESPIRATION</strong></h4>
          <p>Photosynthesis halts; stomata close. Plant performs dark respiration while mycorrhizal root networks absorb Phosphorus and Potassium ions. Night dew enhances soil microbial metabolism.</p>
        `;
      } else {
        label.innerText = "☀️ Day Mode: Active Crop Photosynthesis & Transpiration";
        infoCard.innerHTML = `
          <h4>🌿 Diurnal Agro-Physiological Status: <strong>DAYTIME UPTAKE</strong></h4>
          <p>Solar radiation opens foliar stomata, accelerating transpiration pull. Root xylem drives rapid Nitrogen ($NO_3^-$) uptake. Optimum window for basal application & field irrigation.</p>
        `;
      }
    });
  </script>
</body>
</html>
    """
    return html_code
