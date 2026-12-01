// Neon 3D contribution city. Shared by the headless GIF renderer and the
// interactive GitHub Pages build. Deterministic: frame(t) with t in [0,1)
// produces the same image every time, and t=0 == t=1 for a seamless loop.
import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

const TAU = Math.PI * 2;
const PALETTE = [
  new THREE.Color('#1f6feb'), // low
  new THREE.Color('#58a6ff'),
  new THREE.Color('#a371f7'),
  new THREE.Color('#f778ba'),
  new THREE.Color('#ffa657'), // high
];

function rampColor(v) {
  const x = Math.min(0.9999, Math.max(0, v)) * (PALETTE.length - 1);
  const i = Math.floor(x);
  return PALETTE[i].clone().lerp(PALETTE[i + 1], x - i);
}

// Mulberry32: deterministic RNG so particles look identical across renders.
function rng(seed) {
  return () => {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function create(canvas, data, opts = {}) {
  const { width = 800, height = 420, interactive = false, pixelRatio = 1 } = opts;
  const weeks = data.weeks;                       // [[{count, weekday}, ...], ...]
  const W = weeks.length, D = 7;
  const SP = 1.0, BOX = 0.82;
  const maxCount = Math.max(1, ...weeks.flat().map(d => d.count));

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, alpha: false });
  renderer.setPixelRatio(pixelRatio);
  renderer.setSize(width, height, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#0d1117');
  scene.fog = new THREE.FogExp2('#0d1117', 0.018);

  const camera = new THREE.PerspectiveCamera(38, width / height, 0.1, 400);

  // Lights
  scene.add(new THREE.HemisphereLight('#9ecbff', '#0d1117', 0.55));
  const key = new THREE.DirectionalLight('#ffffff', 1.4);
  key.position.set(-20, 40, 25);
  scene.add(key);
  const rim = new THREE.PointLight('#d2a8ff', 90, 60, 1.6);
  rim.position.set(0, 12, -14);
  scene.add(rim);

  // Platform
  const platW = W * SP + 3, platD = D * SP + 3;
  const plat = new THREE.Mesh(
    new THREE.BoxGeometry(platW, 1.4, platD),
    new THREE.MeshStandardMaterial({ color: '#0b0f17', roughness: 0.55, metalness: 0.6 }),
  );
  plat.position.y = -0.7;
  scene.add(plat);
  const edge = new THREE.LineSegments(
    new THREE.EdgesGeometry(plat.geometry),
    new THREE.LineBasicMaterial({ color: '#58a6ff', transparent: true, opacity: 0.9 }),
  );
  edge.position.copy(plat.position);
  scene.add(edge);

  // Reflective-ish floor grid far below for depth
  const grid = new THREE.GridHelper(260, 130, '#1f6feb', '#161b22');
  grid.position.y = -6;
  grid.material.transparent = true; grid.material.opacity = 0.35;
  scene.add(grid);

  // Bars (instanced). Emissive driven by per-instance colour so bloom catches tall bars.
  const n = W * D;
  const geo = new THREE.BoxGeometry(BOX, 1, BOX);
  geo.translate(0, 0.5, 0);
  const mat = new THREE.MeshStandardMaterial({ roughness: 0.35, metalness: 0.25 });
  const glowU = { value: 0.55 };
  mat.onBeforeCompile = (s) => {
    s.uniforms.uGlow = glowU;
    s.fragmentShader = 'uniform float uGlow;\n' + s.fragmentShader.replace(
      '#include <emissivemap_fragment>',
      '#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb * uGlow;',
    );
  };
  const bars = new THREE.InstancedMesh(geo, mat, n);
  bars.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const cells = [];
  weeks.forEach((wk, wi) => {
    for (let di = 0; di < D; di++) {
      const day = wk.find(d => d.weekday === di);
      const count = day ? day.count : 0;
      const norm = Math.log1p(count) / Math.log1p(maxCount);   // log scale: spikes don't flatten the rest
      const h = count === 0 ? 0.08 : 0.5 + norm * 6;
      const x = (wi - (W - 1) / 2) * SP;
      const z = (di - (D - 1) / 2) * SP;
      const col = count === 0 ? new THREE.Color('#161b22') : rampColor(norm);
      cells.push({ x, z, h, count, col, exists: !!day });
    }
  });
  cells.forEach((c, i) => bars.setColorAt(i, c.col));
  scene.add(bars);

  // Floating sparks above active cells
  const rand = rng(1337);
  const active = cells.filter(c => c.count > 0);
  const SPARKS = 420;
  const sparkBase = new Float32Array(SPARKS * 4); // x, z, phase, speed
  for (let i = 0; i < SPARKS; i++) {
    const c = active.length ? active[Math.floor(rand() * active.length)] : { x: (rand() - 0.5) * W, z: (rand() - 0.5) * D, h: 0 };
    sparkBase.set([c.x + (rand() - 0.5) * 0.7, c.z + (rand() - 0.5) * 0.7, rand(), 1 + Math.floor(rand() * 2)], i * 4);
  }
  const sparkGeo = new THREE.BufferGeometry();
  const sparkPos = new Float32Array(SPARKS * 3);
  sparkGeo.setAttribute('position', new THREE.BufferAttribute(sparkPos, 3));
  const sparks = new THREE.Points(sparkGeo, new THREE.PointsMaterial({
    color: '#9ecbff', size: 0.16, transparent: true, opacity: 0.85, depthWrite: false, blending: THREE.AdditiveBlending,
  }));
  scene.add(sparks);

  // Scanning laser plane sweeping across weeks
  const scanWall = new THREE.Mesh(
    new THREE.PlaneGeometry(D * SP + 1, 7.5),
    new THREE.MeshBasicMaterial({ color: '#3fb950', transparent: true, opacity: 0.05, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }),
  );
  scanWall.rotation.y = Math.PI / 2;
  scene.add(scanWall);

  // Post-processing (MSAA target so bloom doesn't kill antialiasing)
  const rt = new THREE.WebGLRenderTarget(width * pixelRatio, height * pixelRatio, { samples: 4, type: THREE.HalfFloatType });
  const composer = new EffectComposer(renderer, rt);
  composer.addPass(new RenderPass(scene, camera));
  composer.addPass(new UnrealBloomPass(new THREE.Vector2(width, height), 0.7, 0.5, 0.7));
  composer.addPass(new OutputPass());

  const m4 = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  const scl = new THREE.Vector3();
  const pos = new THREE.Vector3();
  const radius = Math.max(W * 0.64, 30);

  function frame(t, { orbit = true } = {}) {
    const ph = t * TAU;
    // Ripple + scanner (both period 1 → seamless loop)
    const scanX = (((t * 2) % 1) - 0.5) * (W * SP + 2);
    scanWall.position.set(scanX, 3.75, 0);
    cells.forEach((c, i) => {
      const dist = Math.hypot(c.x, c.z * 2.2);
      const wave = Math.sin(dist * 0.32 - ph * 2) * 0.5 + 0.5;
      const near = Math.max(0, 1 - Math.abs(c.x - scanX) / 1.6);
      const hh = c.h * (0.82 + 0.18 * wave) + (c.count > 0 ? near * 1.4 : near * 0.25);
      pos.set(c.x, 0, c.z);
      scl.set(1, Math.max(0.05, hh), 1);
      m4.compose(pos, q, scl);
      bars.setMatrixAt(i, m4);
    });
    bars.instanceMatrix.needsUpdate = true;
    glowU.value = 0.7 + 0.2 * Math.sin(ph * 2);

    for (let i = 0; i < SPARKS; i++) {
      const [x, z, p, s] = sparkBase.subarray(i * 4, i * 4 + 4);
      const life = (p + t * s) % 1;
      sparkPos.set([x + Math.sin((life + p) * TAU) * 0.25, 0.4 + life * 11, z], i * 3);
    }
    sparkGeo.attributes.position.needsUpdate = true;
    sparks.material.opacity = 0.85;

    rim.position.set(Math.cos(ph) * 18, 14, Math.sin(ph) * 6);

    if (orbit) {
      const swing = Math.sin(ph) * 0.42;            // ±24° pendulum, seamless
      camera.position.set(Math.sin(swing) * radius, 19 + Math.cos(ph) * 2, Math.cos(swing) * radius * 0.92);
      camera.lookAt(Math.sin(swing) * -6, 1.2, -0.5);
    }
    composer.render();
  }

  let controls = null;
  if (interactive) {
    controls = new OrbitControls(camera, canvas);
    controls.enableDamping = true;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 0.6;
    controls.target.set(0, 1.6, 0);
    camera.position.set(0, radius * 0.62, radius * 0.78);
    controls.maxPolarAngle = Math.PI * 0.47;
    controls.minDistance = 10; controls.maxDistance = radius * 3;
  }

  function resize(w, h) {
    renderer.setSize(w, h, false);
    composer.setSize(w, h);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }

  return { frame, resize, controls, renderer };
}
