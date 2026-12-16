/* ES: Carga segura y diferida del visor 3D, con estados y recuperación visible. */
/* EN: Secure lazy loading for the 3D viewer with visible status and recovery. */
(function () {
  'use strict';

  const controllerScript = document.currentScript;
  const MODEL_VIEWER_SRC = controllerScript && controllerScript.dataset.modelViewerLibraryUrl;
  let loaderPromise = null;
  let loaderScript = null;

  function statusFor(viewer) {
    const parent = viewer.parentElement;
    return parent ? parent.querySelector('[data-model-status]') : null;
  }

  function setStatus(viewer, state, message) {
    const status = statusFor(viewer);
    if (!status) return;
    status.hidden = state === 'loaded';
    status.classList.toggle('is-error', state === 'error');
    status.textContent = message || '';
  }

  function ensureLibrary() {
    if (window.customElements && window.customElements.get('model-viewer')) return Promise.resolve();
    if (loaderPromise) return loaderPromise;
    loaderPromise = new Promise(function (resolve, reject) {
      if (!MODEL_VIEWER_SRC) {
        reject(new Error('model-viewer-local-url'));
        return;
      }
      const script = document.createElement('script');
      loaderScript = script;
      const resolvedSrc = new URL(MODEL_VIEWER_SRC, window.location.href);
      const vendorBase = new URL('.', resolvedSrc).href;
      window.ModelViewerElement = Object.assign(window.ModelViewerElement || {}, {
        dracoDecoderLocation: vendorBase + 'draco/',
        ktx2TranscoderLocation: vendorBase + 'basis/',
        lottieLoaderLocation: vendorBase + 'lottie-loader.js',
      });
      script.type = 'module';
      script.src = resolvedSrc.href;
      script.onload = function () {
        window.customElements.whenDefined('model-viewer').then(resolve).catch(reject);
      };
      script.onerror = function () { reject(new Error('model-viewer-load')); };
      document.head.appendChild(script);
    }).catch(function (error) {
      if (loaderScript) loaderScript.remove();
      loaderScript = null;
      loaderPromise = null;
      throw error;
    });
    return loaderPromise;
  }

  /* ES: Encuadre automático solo si el modelo no cabe en la cámara fija (escala en cm/mm o desplazado). */
  /*     Los modelos que ya encajan conservan exactamente sus atributos. */
  /* EN: Auto-framing only when the model does not fit the fixed camera (cm/mm scale or offset). */
  /*     Models that already fit keep their attributes untouched. */
  const FIXED_FIT_MIN = 1.2;
  const FIXED_FIT_MAX = 4.5;

  function frameModel(viewer) {
    if (typeof viewer.getDimensions !== 'function') return;
    const size = viewer.getDimensions();
    const radius = Math.sqrt(size.x * size.x + size.y * size.y + size.z * size.z) / 2;
    if (!isFinite(radius) || radius <= 0 || (radius >= FIXED_FIT_MIN && radius <= FIXED_FIT_MAX)) return;
    const fov = parseFloat(viewer.getAttribute('field-of-view')) || 30;
    const distance = radius / Math.sin((fov / 2) * Math.PI / 180);
    const fmt = function (n) { return Number(n.toPrecision(4)) + 'm'; };
    if (typeof viewer.getBoundingBoxCenter === 'function') {
      const c = viewer.getBoundingBoxCenter();
      viewer.setAttribute('camera-target', fmt(c.x) + ' ' + fmt(c.y) + ' ' + fmt(c.z));
    }
    viewer.setAttribute('min-camera-orbit', 'auto auto ' + fmt(distance * 0.3));
    viewer.setAttribute('max-camera-orbit', 'auto auto ' + fmt(distance * 3));
    viewer.setAttribute('camera-orbit', '35deg 72deg ' + fmt(distance * 1.05));
    viewer.dataset.modelAutoFramed = '1';
    if (typeof viewer.jumpCameraToGoal === 'function') viewer.jumpCameraToGoal();
  }

  function loadViewer(viewer) {
    if (!viewer || viewer.dataset.modelReady === '1') return;
    const source = viewer.dataset.modelSrc;
    if (!source) {
      setStatus(viewer, 'error', 'No existe un archivo 3D disponible para este vehículo.');
      return;
    }
    viewer.dataset.modelReady = '1';
    setStatus(viewer, 'loading', 'Cargando modelo 3D…');
    ensureLibrary().then(function () {
      viewer.addEventListener('load', function () { frameModel(viewer); setStatus(viewer, 'loaded', ''); }, { once: true });
      viewer.addEventListener('error', function () {
        viewer.dataset.modelReady = '0';
        viewer.removeAttribute('src');
        setStatus(viewer, 'error', 'No se pudo cargar el modelo 3D. Revisa el archivo o inténtalo nuevamente.');
      }, { once: true });
      viewer.setAttribute('src', source);
    }).catch(function () {
      viewer.dataset.modelReady = '0';
      setStatus(viewer, 'error', 'El componente local del visor 3D no está disponible. Inténtalo nuevamente.');
    });
  }

  function prepare(viewer) {
    if (!viewer || viewer.dataset.modelPrepared === '1') return;
    viewer.dataset.modelPrepared = '1';
    viewer.addEventListener('vinova:model-show', function () { loadViewer(viewer); });
    const panel = viewer.closest('[data-modal-panel="experience"]');
    if (panel) {
      const tab = document.querySelector('[aria-controls="' + panel.id + '"]');
      if (tab) tab.addEventListener('click', function () { loadViewer(viewer); });
    }
    const reset = viewer.parentElement && viewer.parentElement.querySelector('[data-model-reset]');
    if (reset) {
      reset.addEventListener('click', function () {
        loadViewer(viewer);
        if (typeof viewer.resetTurntableRotation === 'function') viewer.resetTurntableRotation(0);
        viewer.cameraOrbit = viewer.getAttribute('camera-orbit') || '35deg 72deg 7m';
        viewer.fieldOfView = viewer.getAttribute('field-of-view') || '30deg';
        if (typeof viewer.jumpCameraToGoal === 'function') viewer.jumpCameraToGoal();
      });
    }
    if (!viewer.hidden && !panel) loadViewer(viewer);
  }

  function scan(root) {
    if (!root || !root.querySelectorAll) return;
    if (root.matches && root.matches('model-viewer[data-model-src]')) prepare(root);
    root.querySelectorAll('model-viewer[data-model-src]').forEach(prepare);
  }

  scan(document);
  if (window.MutationObserver) {
    new MutationObserver(function (mutations) {
      mutations.forEach(function (mutation) {
        mutation.addedNodes.forEach(function (node) { if (node.nodeType === 1) scan(node); });
      });
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
})();
