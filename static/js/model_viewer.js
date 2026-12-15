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
      viewer.addEventListener('load', function () { setStatus(viewer, 'loaded', ''); }, { once: true });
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
