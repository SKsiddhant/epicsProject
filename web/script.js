/**
 * TerraAI — Frontend Application Logic
 * Integrates Three.js 3D Globe, Animated Lamp Physics, Diurnal Toggle, and ML APIs.
 */

import * as THREE from "https://esm.sh/three@0.133.1/build/three.module";
import { OrbitControls } from "https://esm.sh/three@0.133.1/examples/jsm/controls/OrbitControls";

// =============================================================================
// 1. DIURNAL AGRO-PHOTOPERIOD SWITCHER (Day / Night Mode)
// =============================================================================
const switchBtn = document.getElementById('switchBtn');
const toggleModeIcon = document.getElementById('toggleModeIcon');
const diurnalBannerIcon = document.getElementById('diurnalBannerIcon');
const diurnalTitle = document.getElementById('diurnalTitle');
const diurnalDesc = document.getElementById('diurnalDesc');
const pageStars = document.getElementById('pageStars');
const starsTrack = document.getElementById('starsTrack');

let isNight = false;

// Generate stars for night sky
for (let i = 0; i < 45; i++) {
  const s = document.createElement('span');
  s.style.left = (Math.random() * 100) + '%';
  s.style.top = (Math.random() * 100) + '%';
  s.style.animationDelay = (Math.random() * 3) + 's';
  pageStars.appendChild(s);
}

for (let i = 0; i < 10; i++) {
  const s = document.createElement('span');
  s.style.left = (Math.random() * 70 + 15) + '%';
  s.style.top = (Math.random() * 60 + 20) + '%';
  starsTrack.appendChild(s);
}

function setDiurnalState(night) {
  isNight = night;
  document.body.classList.toggle('night', isNight);
  document.body.classList.toggle('day', !isNight);

  if (isNight) {
    toggleModeIcon.innerText = "🌙";
    diurnalBannerIcon.innerText = "🌙";
    diurnalTitle.innerHTML = "Diurnal Photoperiod Phase: <strong>Nocturnal Respiration & Root Assimilation</strong>";
    diurnalDesc.innerText = "Photosynthesis ceases and foliar stomata close. Mycorrhizal fungal networks and root hairs actively absorb soil Phosphorus and Potassium ions. Night dew deposition optimizes microbial metabolism.";
  } else {
    toggleModeIcon.innerText = "☀️";
    diurnalBannerIcon.innerText = "☀️";
    diurnalTitle.innerHTML = "Diurnal Photoperiod Phase: <strong>Daytime Transpiration Pull</strong>";
    diurnalDesc.innerText = "Stomata are open under solar irradiation. Transpiration pull accelerates Nitrate (NO₃⁻) uptake through root xylem. Recommended window for irrigation and basal fertilizer application.";
  }
}

if (switchBtn) {
  switchBtn.addEventListener('click', () => setDiurnalState(!isNight));
}

// =============================================================================
// 2. INTERACTIVE ANIMATED LAMP (Physics Pull-Cord & Fireflies)
// =============================================================================
const lampStage = document.getElementById('lampStage');
const stringHandle = document.getElementById('stringHandle');
const stringPath = document.getElementById('stringPath');
const lampStatusText = document.getElementById('lampStatusText');
const firefliesContainer = document.getElementById('firefliesContainer');

let isLampOn = true;
let isDraggingHandle = false;
let dragStartY = 0;

function createFireflies() {
  firefliesContainer.innerHTML = '';
  for (let i = 0; i < 20; i++) {
    const f = document.createElement('div');
    f.className = 'firefly';
    f.style.left = (Math.random() * 100) + '%';
    f.style.top = (Math.random() * 100) + '%';
    f.style.animationDelay = (Math.random() * 4) + 's';
    firefliesContainer.appendChild(f);
  }
}

createFireflies();

function setLampState(on) {
  isLampOn = on;
  lampStage.classList.toggle('lamp-on', isLampOn);
  if (isLampOn) {
    createFireflies();
    lampStatusText.innerText = "Research Lamp Active • Desk Illuminated";
  } else {
    firefliesContainer.innerHTML = '';
    lampStatusText.innerText = "Lamp Inactive • Pull Cord to Illuminate";
  }
}

if (stringHandle) {
  // Mouse Drag Events
  stringHandle.addEventListener('mousedown', (e) => {
    isDraggingHandle = true;
    dragStartY = e.clientY;
    e.preventDefault();
  });

  window.addEventListener('mousemove', (e) => {
    if (!isDraggingHandle) return;
    const dy = Math.max(0, Math.min(e.clientY - dragStartY, 65));
    stringPath.setAttribute('d', `M 0 0 L 0 ${75 + dy}`);
    stringHandle.style.top = (180 + dy) + 'px';
  });

  window.addEventListener('mouseup', () => {
    if (!isDraggingHandle) return;
    isDraggingHandle = false;
    stringPath.setAttribute('d', 'M 0 0 L 0 75');
    stringHandle.style.top = '180px';
    setLampState(!isLampOn);
  });

  // Touch Drag Events (Mobile)
  stringHandle.addEventListener('touchstart', (e) => {
    isDraggingHandle = true;
    dragStartY = e.touches[0].clientY;
  });

  window.addEventListener('touchmove', (e) => {
    if (!isDraggingHandle) return;
    const dy = Math.max(0, Math.min(e.touches[0].clientY - dragStartY, 65));
    stringPath.setAttribute('d', `M 0 0 L 0 ${75 + dy}`);
    stringHandle.style.top = (180 + dy) + 'px';
  });

  window.addEventListener('touchend', () => {
    if (!isDraggingHandle) return;
    isDraggingHandle = false;
    stringPath.setAttribute('d', 'M 0 0 L 0 75');
    stringHandle.style.top = '180px';
    setLampState(!isLampOn);
  });
}

// =============================================================================
// 3. THREE.JS 3D GLOBAL EARTH & SOIL EXPLORER
// =============================================================================
const globeWrapper = document.querySelector(".globe-wrapper");
const canvas3D = document.getElementById("globe-3d");
const canvas2D = document.getElementById("globe-2d-overlay");
const globePopup = document.getElementById("globePopup");

let renderer, scene, camera, rayCaster, controls;
let overlayCtx = canvas2D ? canvas2D.getContext("2d") : null;
let coordinates2D = [0, 0];
let pointer, globeMesh, mapMaterial;
let globeClock, globeMouse;
let popupVisible = false;
let popupOpenTl, popupCloseTl;
let draggedGlobe = false;

if (globeWrapper && canvas3D) {
  initGlobeScene();
  window.addEventListener("resize", updateGlobeSize);
}

function initGlobeScene() {
  renderer = new THREE.WebGLRenderer({ canvas: canvas3D, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

  scene = new THREE.Scene();
  camera = new THREE.OrthographicCamera(-1.1, 1.1, 1.1, -1.1, 0, 3);
  camera.position.z = 1.1;

  rayCaster = new THREE.Raycaster();
  rayCaster.far = 1.15;
  globeMouse = new THREE.Vector2(-1, -1);
  globeClock = new THREE.Clock();

  controls = new OrbitControls(camera, canvas3D);
  controls.enablePan = false;
  controls.enableZoom = false;
  controls.enableDamping = true;
  controls.minPolarAngle = 0.4 * Math.PI;
  controls.maxPolarAngle = 0.6 * Math.PI;
  controls.autoRotate = true;
  controls.autoRotateSpeed = 0.7;

  let ts;
  controls.addEventListener("start", () => { ts = Date.now(); });
  controls.addEventListener("end", () => { draggedGlobe = (Date.now() - ts) > 300; });

  new THREE.TextureLoader().load(
    "https://ksenia-k.com/img/earth-map-colored.png",
    (mapTex) => {
      mapTex.repeat.set(1, 1);
      create3DGlobe(mapTex);
      create3DPointer();
      createPopupAnimationTimelines();
      addGlobeEvents();
      updateGlobeSize();
      renderGlobe();
    }
  );
}

function create3DGlobe(mapTex) {
  const globeGeometry = new THREE.IcosahedronGeometry(1, 24);
  mapMaterial = new THREE.ShaderMaterial({
    vertexShader: document.getElementById("vertex-shader-map").textContent,
    fragmentShader: document.getElementById("fragment-shader-map").textContent,
    uniforms: {
      u_map_tex: { type: "t", value: mapTex },
      u_dot_size: { type: "f", value: 0 },
      u_pointer: { type: "v3", value: new THREE.Vector3(0, 0, 1) },
      u_time_since_click: { value: 0 },
    },
    transparent: true
  });

  const globePoints = new THREE.Points(globeGeometry, mapMaterial);
  scene.add(globePoints);

  globeMesh = new THREE.Mesh(
    globeGeometry,
    new THREE.MeshBasicMaterial({ color: 0x1b5e20, transparent: true, opacity: 0.12 })
  );
  scene.add(globeMesh);
}

function create3DPointer() {
  const geom = new THREE.SphereGeometry(0.045, 16, 16);
  const mat = new THREE.MeshBasicMaterial({ color: 0x4caf50, transparent: true, opacity: 0 });
  pointer = new THREE.Mesh(geom, mat);
  scene.add(pointer);
}

function getAgroInfoFromCoords(lat, lng) {
  let region = "Global Agricultural Zone";
  let soil = "Mixed Arable Soil";
  let crop = "Cereals & Forage";
  let fert = "Balanced NPK 17-17-17";

  if (lat >= 8 && lat <= 35 && lng >= 68 && lng <= 97) {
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
  }

  const latStr = `${Math.abs(lat).toFixed(2)}° ${lat >= 0 ? 'N' : 'S'}`;
  const lngStr = `${Math.abs(lng).toFixed(2)}° ${lng >= 0 ? 'E' : 'W'}`;

  return `
    <strong>📍 ${region}</strong><br/>
    <span style="color:#777; font-size:11px;">${latStr}, ${lngStr}</span><br/>
    <span style="display:inline-block; background:#e8f5e9; color:#2e7d32; padding:2px 6px; border-radius:4px; font-weight:600; margin-top:4px;">Soil: ${soil}</span><br/>
    🌱 <b>Crops:</b> ${crop}<br/>
    🧪 <b>Fertilizer:</b> ${fert}
  `;
}

function addGlobeEvents() {
  globeWrapper.addEventListener("mousemove", (e) => {
    globeMouse.x = (e.clientX - globeWrapper.offsetLeft) / globeWrapper.offsetWidth * 2 - 1;
    globeMouse.y = -((e.clientY - globeWrapper.offsetTop) / globeWrapper.offsetHeight) * 2 + 1;
  });

  globeWrapper.addEventListener("click", (e) => {
    if (!draggedGlobe) {
      globeMouse.x = (e.clientX - globeWrapper.offsetLeft) / globeWrapper.offsetWidth * 2 - 1;
      globeMouse.y = -((e.clientY - globeWrapper.offsetTop) / globeWrapper.offsetHeight) * 2 + 1;

      rayCaster.setFromCamera(globeMouse, camera);
      const intersects = rayCaster.intersectObject(globeMesh);
      if (intersects.length) {
        const norm = intersects[0].face.normal.clone();
        pointer.position.set(norm.x, norm.y, norm.z);
        mapMaterial.uniforms.u_pointer.value = norm;

        const lat = 90 - Math.acos(norm.y) * 180 / Math.PI;
        const lng = (270 + Math.atan2(norm.x, norm.z) * 180 / Math.PI) % 360 - 180;

        globePopup.innerHTML = getAgroInfoFromCoords(lat, lng);
        showGlobePopup(true);
        globeClock.start();
      }
    }
  });
}

function updateGlobeOverlayGraphic() {
  let pPos = pointer.position.clone();
  pPos.applyMatrix4(globeMesh.matrixWorld);
  const proj = pPos.clone();
  proj.project(camera);

  coordinates2D[0] = (proj.x + 1) * globeWrapper.offsetWidth * 0.5;
  coordinates2D[1] = (1 - proj.y) * globeWrapper.offsetHeight * 0.5;

  pPos.applyMatrix4(controls.object.matrixWorldInverse);

  if (pPos.z > -1) {
    if (!popupVisible) {
      popupVisible = true;
      showGlobePopup(false);
    }
    let popupX = coordinates2D[0] - (proj.x * globeWrapper.offsetWidth * 0.25);
    let popupY = coordinates2D[1] + (proj.y > 0.6 ? 20 : -20);

    gsap.set(globePopup, {
      x: popupX,
      y: popupY,
      xPercent: -35,
      yPercent: proj.y > 0.6 ? 0 : -100
    });

    overlayCtx.strokeStyle = "#4caf50";
    overlayCtx.lineWidth = 2.5;
    overlayCtx.clearRect(0, 0, globeWrapper.offsetWidth, globeWrapper.offsetHeight);
    overlayCtx.beginPath();
    overlayCtx.moveTo(coordinates2D[0], coordinates2D[1]);
    overlayCtx.lineTo(popupX, popupY);
    overlayCtx.stroke();
  } else {
    if (popupVisible) {
      popupOpenTl.pause(0);
      popupCloseTl.play(0);
    }
    popupVisible = false;
  }
}

function createPopupAnimationTimelines() {
  popupOpenTl = gsap.timeline({ paused: true })
    .to(pointer.material, { duration: 0.2, opacity: 1 }, 0)
    .fromTo(canvas2D, { opacity: 0 }, { duration: 0.3, opacity: 1 }, 0.15)
    .fromTo(globePopup, { opacity: 0, scale: 0.9 }, { duration: 0.1, opacity: 1, scale: 1 }, 0.25);

  popupCloseTl = gsap.timeline({ paused: true })
    .to(pointer.material, { duration: 0.3, opacity: 0.2 }, 0)
    .to(canvas2D, { duration: 0.3, opacity: 0 }, 0)
    .to(globePopup, { duration: 0.3, opacity: 0, scale: 0.9 }, 0);
}

function showGlobePopup(lifted) {
  if (lifted) {
    let pLifted = pointer.position.clone().multiplyScalar(1.25);
    gsap.from(pointer.position, {
      duration: 0.25,
      x: pLifted.x,
      y: pLifted.y,
      z: pLifted.z,
      ease: "power3.out"
    });
  }
  popupCloseTl.pause(0);
  popupOpenTl.play(0);
}

function renderGlobe() {
  mapMaterial.uniforms.u_time_since_click.value = globeClock.getElapsedTime();
  if (pointer) updateGlobeOverlayGraphic();
  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(renderGlobe);
}

function updateGlobeSize() {
  const minSide = Math.min(globeWrapper.offsetWidth, 500);
  renderer.setSize(minSide, minSide);
  canvas2D.width = canvas2D.height = minSide;
  mapMaterial.uniforms.u_dot_size.value = 0.038 * minSide;
}

// =============================================================================
// 4. COMPUTER VISION SOIL PHOTO ANALYSIS
// =============================================================================
const dropZone = document.getElementById('dropZone');
const soilFileInput = document.getElementById('soilFileInput');
const imagePreview = document.getElementById('imagePreview');
const previewOverlay = document.getElementById('previewOverlay');

const detectedSoilClass = document.getElementById('detectedSoilClass');
const detectedSoilConf = document.getElementById('detectedSoilConf');
const soilDescText = document.getElementById('soilDescText');
const dominantColorBox = document.getElementById('dominantColorBox');
const dominantColorHex = document.getElementById('dominantColorHex');
const soilTextureVal = document.getElementById('soilTextureVal');
const soilOrganicVal = document.getElementById('soilOrganicVal');
const soilMoistVal = document.getElementById('soilMoistVal');
const cropTagsContainer = document.getElementById('cropTagsContainer');
const btnTransferToFertilizer = document.getElementById('btnTransferToFertilizer');

// Specimen buttons
const sampleButtons = document.querySelectorAll('.sample-btn');
sampleButtons.forEach(btn => {
  btn.addEventListener('click', () => {
    sampleButtons.forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const spec = btn.getAttribute('data-specimen');
    loadSampleSpecimen(spec);
  });
});

async function loadSampleSpecimen(specimen) {
  previewOverlay.classList.add('show');
  try {
    const res = await fetch(`/api/analyze/sample-soil/${specimen}`);
    const data = await res.json();
    if (data.status === 'success') {
      imagePreview.src = `/data/sample_soils/${specimen}_soil.jpg`;
      updateVisionResultsUI(data.data);
    }
  } catch (err) {
    console.error("Error loading sample specimen:", err);
  } finally {
    previewOverlay.classList.remove('show');
  }
}

if (dropZone) {
  dropZone.addEventListener('click', () => soilFileInput.click());

  dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.style.borderColor = 'var(--accent-green)';
  });

  dropZone.addEventListener('dragleave', () => {
    dropZone.style.borderColor = 'var(--border-glass)';
  });

  dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.style.borderColor = 'var(--border-glass)';
    if (e.dataTransfer.files.length) {
      handleFileUpload(e.dataTransfer.files[0]);
    }
  });
}

if (soilFileInput) {
  soilFileInput.addEventListener('change', (e) => {
    if (e.target.files.length) {
      handleFileUpload(e.target.files[0]);
    }
  });
}

async function handleFileUpload(file) {
  const reader = new FileReader();
  reader.onload = (e) => {
    imagePreview.src = e.target.result;
  };
  reader.readAsDataURL(file);

  previewOverlay.classList.add('show');
  const formData = new FormData();
  formData.append('file', file);

  try {
    const res = await fetch('/api/analyze/soil-image', {
      method: 'POST',
      body: formData
    });
    const data = await res.json();
    if (data.status === 'success') {
      updateVisionResultsUI(data.data);
    }
  } catch (err) {
    console.error("Error analyzing uploaded photo:", err);
  } finally {
    previewOverlay.classList.remove('show');
  }
}

function updateVisionResultsUI(data) {
  detectedSoilClass.innerText = `${data.predicted_soil_type} Soil`;
  detectedSoilConf.innerText = `${data.confidence_pct}% Match`;
  soilDescText.innerText = data.agronomic_profile.description;

  dominantColorBox.style.backgroundColor = data.color_metrics.dominant_hex;
  dominantColorHex.innerText = data.color_metrics.dominant_hex;
  soilTextureVal.innerText = data.texture_metrics.texture_classification;
  soilOrganicVal.innerText = data.color_metrics.organic_matter_estimate;
  soilMoistVal.innerText = data.agronomic_profile.moisture_retention;

  // Update crop tags
  cropTagsContainer.innerHTML = '';
  data.agronomic_profile.typical_crops.forEach(c => {
    const span = document.createElement('span');
    span.className = 'crop-tag';
    span.innerText = c;
    cropTagsContainer.appendChild(span);
  });

  // Store globally for transfer button
  window.lastDetectedSoil = data;
}

if (btnTransferToFertilizer) {
  btnTransferToFertilizer.addEventListener('click', () => {
    if (!window.lastDetectedSoil) return;
    const soil = window.lastDetectedSoil;
    const sel = document.getElementById('inputSoilType');
    if (sel) sel.value = soil.predicted_soil_type;

    document.getElementById('sliderN').value = soil.baseline_nutrients.N;
    document.getElementById('sliderP').value = soil.baseline_nutrients.P;
    document.getElementById('sliderK').value = soil.baseline_nutrients.K;

    updateSliderLabels();
    document.getElementById('recommender').scrollIntoView({ behavior: 'smooth' });
    document.getElementById('activeSoilBadge').innerText = `Soil: ${soil.predicted_soil_type}`;
    triggerFertilizerRec();
  });
}

// =============================================================================
// 5. FERTILIZER & CROP RECOMMENDATION ENGINE
// =============================================================================
const sliderN = document.getElementById('sliderN');
const sliderP = document.getElementById('sliderP');
const sliderK = document.getElementById('sliderK');
const sliderMoist = document.getElementById('sliderMoist');
const sliderTemp = document.getElementById('sliderTemp');
const sliderHum = document.getElementById('sliderHum');
const inputAcres = document.getElementById('inputAcres');
const inputSoilType = document.getElementById('inputSoilType');
const inputCropType = document.getElementById('inputCropType');

function updateSliderLabels() {
  document.getElementById('valN').innerText = `${sliderN.value} kg/ha`;
  document.getElementById('valP').innerText = `${sliderP.value} kg/ha`;
  document.getElementById('valK').innerText = `${sliderK.value} kg/ha`;
  document.getElementById('valMoist').innerText = `${sliderMoist.value}%`;
  document.getElementById('valTemp').innerText = `${sliderTemp.value}°C`;
  document.getElementById('valHum').innerText = `${sliderHum.value}%`;
}

[sliderN, sliderP, sliderK, sliderMoist, sliderTemp, sliderHum].forEach(slider => {
  if (slider) {
    slider.addEventListener('input', () => {
      updateSliderLabels();
      triggerFertilizerRec();
    });
  }
});

if (inputSoilType) inputSoilType.addEventListener('change', triggerFertilizerRec);
if (inputCropType) inputCropType.addEventListener('change', triggerFertilizerRec);
if (inputAcres) inputAcres.addEventListener('input', triggerFertilizerRec);

window.handleRecSubmit = function(e) {
  e.preventDefault();
  triggerFertilizerRec();
};

async function triggerFertilizerRec() {
  const reqData = {
    soil_type: inputSoilType.value,
    crop_type: inputCropType.value,
    N: parseFloat(sliderN.value),
    P: parseFloat(sliderP.value),
    K: parseFloat(sliderK.value),
    moisture: parseFloat(sliderMoist.value),
    temperature: parseFloat(sliderTemp.value),
    humidity: parseFloat(sliderHum.value),
    land_area_acres: parseFloat(inputAcres.value) || 1.0
  };

  try {
    const res = await fetch('/api/predict/fertilizer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(reqData)
    });
    const data = await res.json();
    if (data.status === 'success') {
      renderFertilizerOutput(data.data);
    }
  } catch (err) {
    console.error("Error calling fertilizer API:", err);
  }
}

function renderFertilizerOutput(d) {
  document.getElementById('recommendedFertName').innerText = d.recommended_fertilizer;
  document.getElementById('recommendedFertDesc').innerText = d.dosage_and_schedule.description;
  document.getElementById('recConfBadge').innerText = `Confidence: ${d.confidence_pct}%`;

  document.getElementById('dosagePerAcre').innerText = `${d.dosage_and_schedule.dosage_per_acre_kg} kg/acre`;
  document.getElementById('dosageTotalKg').innerText = `${d.dosage_and_schedule.total_amount_kg} kg`;
  document.getElementById('dosageAreaSub').innerText = `For ${d.dosage_and_schedule.land_area_acres} Acres`;
  document.getElementById('dosageBags').innerText = `${d.dosage_and_schedule.bags_50kg} Bags`;

  // Render split schedule
  const timeline = document.getElementById('scheduleTimeline');
  timeline.innerHTML = '';
  d.dosage_and_schedule.schedule.forEach(step => {
    const item = document.createElement('div');
    item.className = 'timeline-step';
    item.innerHTML = `<strong>• ${step.stage} (${step.ratio} — ${step.amount_kg} kg):</strong> ${step.instructions}`;
    timeline.appendChild(item);
  });

  // Render organic bio-fertilizer
  if (d.organic_alternatives && d.organic_alternatives.length > 0) {
    const firstOrg = d.organic_alternatives[0].advice;
    document.getElementById('bioName').innerText = firstOrg.biofertilizer;
    document.getElementById('bioSource').innerText = firstOrg.organic_source;
    document.getElementById('bioDose').innerText = firstOrg.dosage_guideline;
  }
}

// Initial trigger on load
triggerFertilizerRec();

// =============================================================================
// 6. IOT SENSOR NODE TELEMETRY POLLING
// =============================================================================
window.pollTelemetry = async function() {
  const scenario = document.getElementById('iotScenarioSelect').value;
  try {
    const res = await fetch(`/api/iot/telemetry?scenario=${scenario}`);
    const data = await res.json();
    if (data.status === 'success') {
      const p = data.data;
      const t = p.telemetry;
      const hw = p.hardware_info;

      document.getElementById('termNode').innerText = p.node_id;
      document.getElementById('termHex').innerText = hw.packet_hex;
      document.getElementById('termRssi').innerText = `${hw.rssi_dbm} dBm`;
      document.getElementById('termBatt').innerText = `${hw.battery_level_pct}%`;

      document.getElementById('tN').innerText = `${t.Nitrogen} mg/kg`;
      document.getElementById('tP').innerText = `${t.Phosphorous} mg/kg`;
      document.getElementById('tK').innerText = `${t.Potassium} mg/kg`;
      document.getElementById('tMoist').innerText = `${t.Moisture}%`;
      document.getElementById('tTemp').innerText = `${t.Temperature} °C`;
      document.getElementById('tHum').innerText = `${t.Humidity}%`;
      document.getElementById('tPH').innerText = `${t.pH}`;
      document.getElementById('tRain').innerText = `${t.Rainfall} mm`;
    }
  } catch (err) {
    console.error("Error polling IoT telemetry:", err);
  }
};

pollTelemetry();

// =============================================================================
// 7. FLUID CURSOR SIMULATION (From Portfolio SplashCursor)
// =============================================================================
const fluidCanvas = document.getElementById('fluidCanvas');
if (fluidCanvas) {
  const ctx = fluidCanvas.getContext('2d');
  let width = (fluidCanvas.width = window.innerWidth);
  let height = (fluidCanvas.height = window.innerHeight);

  window.addEventListener('resize', () => {
    width = fluidCanvas.width = window.innerWidth;
    height = fluidCanvas.height = window.innerHeight;
  });

  const particles = [];
  const colors = [
    'rgba(76, 175, 80, 0.7)',
    'rgba(129, 199, 132, 0.7)',
    'rgba(255, 213, 79, 0.7)',
    'rgba(16, 185, 129, 0.7)',
    'rgba(245, 158, 11, 0.6)'
  ];

  window.addEventListener('mousemove', (e) => {
    for (let i = 0; i < 3; i++) {
      particles.push({
        x: e.clientX + (Math.random() - 0.5) * 12,
        y: e.clientY + (Math.random() - 0.5) * 12,
        vx: (Math.random() - 0.5) * 2.5,
        vy: (Math.random() - 0.5) * 2.5,
        radius: Math.random() * 14 + 6,
        alpha: 0.8,
        color: colors[Math.floor(Math.random() * colors.length)]
      });
    }
    if (particles.length > 90) particles.splice(0, 15);
  });

  function renderFluid() {
    ctx.clearRect(0, 0, width, height);
    for (let i = particles.length - 1; i >= 0; i--) {
      const p = particles[i];
      p.x += p.vx;
      p.y += p.vy;
      p.radius *= 0.95;
      p.alpha -= 0.02;

      if (p.alpha <= 0.05 || p.radius <= 1) {
        particles.splice(i, 1);
        continue;
      }

      ctx.save();
      ctx.globalAlpha = p.alpha;
      ctx.beginPath();
      const grad = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.radius);
      grad.addColorStop(0, p.color);
      grad.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = grad;
      ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
    requestAnimationFrame(renderFluid);
  }
  renderFluid();
}

// =============================================================================
// 8. MAGNETIC BENTO MOUSE-GLOW TRACKER (From Portfolio MagicBento)
// =============================================================================
document.querySelectorAll('.panel.glass-panel').forEach(card => {
  card.addEventListener('mousemove', (e) => {
    const rect = card.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    card.style.setProperty('--glow-x', `${x}px`);
    card.style.setProperty('--glow-y', `${y}px`);
  });
});
