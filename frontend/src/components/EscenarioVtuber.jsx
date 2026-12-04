import { useEffect, useRef } from "react";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { VRMLoaderPlugin, VRMUtils } from "@pixiv/three-vrm";
import "./EscenarioVtuber.css";

const NOMBRES_GUIA = {
  lucy: "Lucy",
  luuk: "Alejo",
};

export default function EscenarioVtuber({
  botActivo,
  onCambiarBot,
  onReiniciar,
  hablando,
  camaraActiva,
  onDeteccionPersona,
  estadoMuseo,
}) {
  const mountRef = useRef(null);
  const videoRef = useRef(null);
  const canvasVisionRef = useRef(null);

  const hablandoRef = useRef(hablando);
  const camaraActivaRef = useRef(camaraActiva);
  const miradaObjetivoRef = useRef({ x: 0, y: 0 });
  const personaPresenteRef = useRef(false);

  useEffect(() => {
    hablandoRef.current = hablando;
  }, [hablando]);

  useEffect(() => {
    camaraActivaRef.current = camaraActiva;
    if (!camaraActiva) {
      miradaObjetivoRef.current = { x: 0, y: 0 };
      personaPresenteRef.current = false;
    }
  }, [camaraActiva]);

  // Deteccion facial y seguimiento de mirada silencioso en segundo plano (sin recuadro visual)
  useEffect(() => {
    if (!camaraActiva) return;

    let streamLocal = null;
    let intervalo = null;
    let frameAnterior = null;

    async function iniciarCamara() {
      try {
        streamLocal = await navigator.mediaDevices.getUserMedia({
          video: { width: 160, height: 120, facingMode: "user" },
          audio: false,
        });
        if (videoRef.current) {
          videoRef.current.srcObject = streamLocal;
        }

        const faceDetector =
          "FaceDetector" in window
            ? new window.FaceDetector({ fastMode: true, maxDetectedFaces: 1 })
            : null;

        intervalo = setInterval(async () => {
          const video = videoRef.current;
          const canvas = canvasVisionRef.current;
          if (!video || !canvas || video.readyState < 2) return;

          const ctx = canvas.getContext("2d", { willReadFrequently: true });
          ctx.drawImage(video, 0, 0, 160, 120);

          let detectado = false;
          let normX = 0;
          let normY = 0;

          if (faceDetector) {
            try {
              const rostros = await faceDetector.detect(canvas);
              if (rostros.length > 0) {
                const box = rostros[0].boundingBox;
                const centroX = box.x + box.width / 2;
                const centroY = box.y + box.height / 2;
                normX = -((centroX / 160) * 2 - 1);
                normY = -((centroY / 120) * 2 - 1);
                detectado = true;
              }
            } catch {
              // Respaldo por movimiento
            }
          }

          if (!detectado) {
            const imgData = ctx.getImageData(0, 0, 160, 120).data;
            if (frameAnterior) {
              let sumX = 0;
              let sumY = 0;
              let puntos = 0;

              for (let y = 0; y < 120; y += 2) {
                for (let x = 0; x < 160; x += 2) {
                  const i = (y * 160 + x) * 4;
                  const diff =
                    Math.abs(imgData[i] - frameAnterior[i]) +
                    Math.abs(imgData[i + 1] - frameAnterior[i + 1]);
                  if (diff > 48) {
                    sumX += x;
                    sumY += y;
                    puntos++;
                  }
                }
              }

              if (puntos > 35) {
                const cx = sumX / puntos;
                const cy = sumY / puntos;
                normX = -((cx / 160) * 2 - 1);
                normY = -((cy / 120) * 2 - 1);
                detectado = true;
              }
            }
            frameAnterior = new Uint8ClampedArray(imgData);
          }

          if (detectado) {
            miradaObjetivoRef.current = {
              x: Math.max(-1, Math.min(1, normX)),
              y: Math.max(-0.7, Math.min(0.7, normY)),
            };
            if (!personaPresenteRef.current) {
              personaPresenteRef.current = true;
              onDeteccionPersona();
            }
          }
        }, 200);
      } catch (err) {
        console.warn("No se pudo acceder a la camara:", err);
      }
    }

    iniciarCamara();

    return () => {
      if (intervalo) clearInterval(intervalo);
      if (streamLocal) {
        streamLocal.getTracks().forEach((track) => track.stop());
      }
    };
  }, [camaraActiva, onDeteccionPersona]);

  // Escena 3D en Three.js (carga lucy.vrm o luuk.vrm)
  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;

    const width = container.clientWidth;
    const height = container.clientHeight;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(30, width / height, 0.1, 20);
    camera.position.set(0, 1.4, 1.45);

    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(1);
    container.innerHTML = "";
    container.appendChild(renderer.domElement);

    const luzAmbiental = new THREE.AmbientLight(0xffffff, 1.15);
    scene.add(luzAmbiental);

    const luzPrincipal = new THREE.DirectionalLight(0xe0f2fe, 1.45);
    luzPrincipal.position.set(1.5, 2.5, 2.2);
    scene.add(luzPrincipal);

    const luzContorno = new THREE.DirectionalLight(0x818cf8, 0.85);
    luzContorno.position.set(-1.5, 1.2, -1);
    scene.add(luzContorno);

    let vrmActual = null;
    let alturaBaseCamara = 1.4;
    let grupoAvatar = null;
    let pupilaIzq = null;
    let pupilaDer = null;
    let parpadoIzq = null;
    let parpadoDer = null;
    let bocaMesh = null;
    let cabezaGrupo = null;

    const lookAtTarget = new THREE.Object3D();
    lookAtTarget.position.set(0, 1.4, 2.0);
    scene.add(lookAtTarget);

    function aplicarPosturaNaturalVRM(vrm, tiempo, estaHablando) {
      if (!vrm || !vrm.humanoid) return;

      const leftUpperArm = vrm.humanoid.getNormalizedBoneNode("leftUpperArm");
      const rightUpperArm = vrm.humanoid.getNormalizedBoneNode("rightUpperArm");
      const leftLowerArm = vrm.humanoid.getNormalizedBoneNode("leftLowerArm");
      const rightLowerArm = vrm.humanoid.getNormalizedBoneNode("rightLowerArm");
      const spine = vrm.humanoid.getNormalizedBoneNode("spine");
      const chest = vrm.humanoid.getNormalizedBoneNode("chest");
      const neck = vrm.humanoid.getNormalizedBoneNode("neck");

      const respiracion = Math.sin(tiempo * 2.0) * 0.025;
      const ondaExplicacion = Math.sin(tiempo * 3.6) * 0.07;
      const ondaSecundaria = Math.cos(tiempo * 2.4) * 0.04;

      const objZIzq = estaHablando ? 0.95 + ondaSecundaria : 1.26 + respiracion;
      const objZDer = estaHablando ? -0.95 - ondaSecundaria : -1.26 - respiracion;

      const objXIzq = estaHablando ? -0.22 + ondaExplicacion * 0.5 : 0.06;
      const objXDer = estaHablando ? -0.22 - ondaExplicacion * 0.5 : 0.06;

      const objCodoYIzq = estaHablando ? -0.68 + ondaExplicacion : -0.22;
      const objCodoYDer = estaHablando ? 0.68 - ondaExplicacion : 0.22;

      const velocidadTransicion = 0.08;

      if (leftUpperArm) {
        leftUpperArm.rotation.z += (objZIzq - leftUpperArm.rotation.z) * velocidadTransicion;
        leftUpperArm.rotation.x += (objXIzq - leftUpperArm.rotation.x) * velocidadTransicion;
      }
      if (rightUpperArm) {
        rightUpperArm.rotation.z += (objZDer - rightUpperArm.rotation.z) * velocidadTransicion;
        rightUpperArm.rotation.x += (objXDer - rightUpperArm.rotation.x) * velocidadTransicion;
      }

      if (leftLowerArm) {
        leftLowerArm.rotation.y += (objCodoYIzq - leftLowerArm.rotation.y) * velocidadTransicion;
        leftLowerArm.rotation.z = 0;
      }
      if (rightLowerArm) {
        rightLowerArm.rotation.y += (objCodoYDer - rightLowerArm.rotation.y) * velocidadTransicion;
        rightLowerArm.rotation.z = 0;
      }

      if (spine) {
        spine.rotation.x = respiracion * 0.4;
        spine.rotation.y = Math.sin(tiempo * 0.8) * 0.02;
      }
      if (chest) {
        chest.rotation.x = respiracion * 0.3;
      }

      const targetX = camaraActivaRef.current ? miradaObjetivoRef.current.x : 0;
      const targetY = camaraActivaRef.current ? miradaObjetivoRef.current.y : 0;
      const inclinacionHabla = estaHablando ? Math.sin(tiempo * 2.2) * 0.04 : 0;

      if (neck) {
        neck.rotation.y += (targetX * 0.32 - neck.rotation.y) * 0.08;
        neck.rotation.x += (-targetY * 0.22 - neck.rotation.x) * 0.08;
        neck.rotation.z += (inclinacionHabla - neck.rotation.z) * 0.08;
      }
    }

    function crearAvatarEstilizado() {
      const root = new THREE.Group();
      root.position.set(0, 1.38, 0);

      const esLucy = botActivo === "lucy";
      const colorAcento = esLucy ? 0x38bdf8 : 0x818cf8;
      const colorCabello = esLucy ? 0x1e293b : 0x0f172a;

      const torso = new THREE.Mesh(
        new THREE.CylinderGeometry(0.18, 0.28, 0.42, 24),
        new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.4, metalness: 0.3 })
      );
      torso.position.set(0, -0.34, 0);
      root.add(torso);

      const cuello = new THREE.Mesh(
        new THREE.CylinderGeometry(0.065, 0.075, 0.14, 16),
        new THREE.MeshStandardMaterial({ color: 0xfde2d2, roughness: 0.6 })
      );
      cuello.position.set(0, -0.14, 0);
      root.add(cuello);

      cabezaGrupo = new THREE.Group();

      const cabeza = new THREE.Mesh(
        new THREE.SphereGeometry(0.21, 32, 32),
        new THREE.MeshStandardMaterial({ color: 0xffe8d9, roughness: 0.55 })
      );
      cabeza.scale.set(0.95, 1.05, 0.92);
      cabezaGrupo.add(cabeza);

      const cabello = new THREE.Mesh(
        new THREE.SphereGeometry(0.225, 32, 32, 0, Math.PI * 2, 0, Math.PI * 0.58),
        new THREE.MeshStandardMaterial({ color: colorCabello, roughness: 0.35 })
      );
      cabello.rotation.x = -0.22;
      cabello.position.set(0, 0.02, -0.02);
      cabezaGrupo.add(cabello);

      const ojoBlancoGeo = new THREE.SphereGeometry(0.036, 16, 16);
      const ojoBlancoMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
      const pupilaGeo = new THREE.SphereGeometry(0.021, 16, 16);
      const pupilaMat = new THREE.MeshStandardMaterial({
        color: colorAcento,
        emissive: colorAcento,
        emissiveIntensity: 0.45,
      });

      const ojoIzq = new THREE.Mesh(ojoBlancoGeo, ojoBlancoMat);
      ojoIzq.position.set(-0.075, 0.015, 0.175);
      pupilaIzq = new THREE.Mesh(pupilaGeo, pupilaMat);
      pupilaIzq.position.set(0, 0, 0.022);
      ojoIzq.add(pupilaIzq);

      const ojoDer = new THREE.Mesh(ojoBlancoGeo, ojoBlancoMat);
      ojoDer.position.set(0.075, 0.015, 0.175);
      pupilaDer = new THREE.Mesh(pupilaGeo, pupilaMat);
      pupilaDer.position.set(0, 0, 0.022);
      ojoDer.add(pupilaDer);

      const parpadoGeo = new THREE.SphereGeometry(0.039, 16, 16);
      const parpadoMat = new THREE.MeshStandardMaterial({ color: 0xf5d0ba });
      parpadoIzq = new THREE.Mesh(parpadoGeo, parpadoMat);
      parpadoIzq.position.set(-0.075, 0.015, 0.176);
      parpadoIzq.scale.set(1, 0.05, 1);

      parpadoDer = new THREE.Mesh(parpadoGeo, parpadoMat);
      parpadoDer.position.set(0.075, 0.015, 0.176);
      parpadoDer.scale.set(1, 0.05, 1);

      bocaMesh = new THREE.Mesh(
        new THREE.CapsuleGeometry(0.016, 0.028, 8, 12),
        new THREE.MeshStandardMaterial({ color: 0xbe123c, roughness: 0.4 })
      );
      bocaMesh.rotation.z = Math.PI / 2;
      bocaMesh.position.set(0, -0.078, 0.185);
      bocaMesh.scale.set(0.45, 1, 0.6);

      cabezaGrupo.add(ojoIzq, ojoDer, parpadoIzq, parpadoDer, bocaMesh);
      root.add(cabezaGrupo);
      scene.add(root);
      return root;
    }

    const loader = new GLTFLoader();
    loader.register((parser) => new VRMLoaderPlugin(parser));

    loader.load(
      `/models/${botActivo}.vrm`,
      (gltf) => {
        const vrm = gltf.userData.vrm;
        VRMUtils.rotateVRM0(vrm);
        VRMUtils.removeUnnecessaryJoints(gltf.scene);

        vrm.lookAt.target = lookAtTarget;
        scene.add(vrm.scene);
        vrmActual = vrm;

        aplicarPosturaNaturalVRM(vrm, 0, false);
        vrm.update(0);

        const headNode = vrm.humanoid?.getNormalizedBoneNode("head");
        if (headNode) {
          const headPos = new THREE.Vector3();
          headNode.getWorldPosition(headPos);
          alturaBaseCamara = headPos.y - 0.08;
          camera.position.set(0, alturaBaseCamara, 1.35);
          camera.lookAt(0, alturaBaseCamara, 0);
        }
      },
      undefined,
      () => {
        grupoAvatar = crearAvatarEstilizado();
      }
    );

    const clock = new THREE.Clock();
    let animFrameId;

    function animar() {
      animFrameId = requestAnimationFrame(animar);
      const delta = clock.getDelta();
      const t = clock.getElapsedTime();

      const targetX = camaraActivaRef.current ? miradaObjetivoRef.current.x : 0;
      const targetY = camaraActivaRef.current ? miradaObjetivoRef.current.y : 0;

      const cicloParpadeo = t % 3.6;
      const valorParpadeo = cicloParpadeo > 3.45 ? 1.0 : 0.0;

      const aperturaBoca = hablandoRef.current
        ? 0.35 + Math.abs(Math.sin(t * 14)) * 0.65
        : 0.0;

      if (vrmActual) {
        aplicarPosturaNaturalVRM(vrmActual, t, hablandoRef.current);

        lookAtTarget.position.lerp(
          new THREE.Vector3(targetX * 1.4, alturaBaseCamara + targetY * 0.8, 2.0),
          0.12
        );
        vrmActual.expressionManager?.setValue("blink", valorParpadeo);
        vrmActual.expressionManager?.setValue("aa", aperturaBoca);
        vrmActual.update(delta);
      } else if (grupoAvatar && cabezaGrupo) {
        grupoAvatar.position.y = 1.38 + Math.sin(t * 2.1) * 0.012;
        cabezaGrupo.rotation.y += (targetX * 0.38 - cabezaGrupo.rotation.y) * 0.1;
        cabezaGrupo.rotation.x += (-targetY * 0.25 - cabezaGrupo.rotation.x) * 0.1;

        if (pupilaIzq && pupilaDer) {
          pupilaIzq.position.x = targetX * 0.012;
          pupilaIzq.position.y = targetY * 0.012;
          pupilaDer.position.x = targetX * 0.012;
          pupilaDer.position.y = targetY * 0.012;
        }

        if (parpadoIzq && parpadoDer) {
          const escalaP = valorParpadeo > 0.5 ? 1.05 : 0.05;
          parpadoIzq.scale.y = escalaP;
          parpadoDer.scale.y = escalaP;
        }

        if (bocaMesh) {
          bocaMesh.scale.x = 0.4 + aperturaBoca * 0.95;
        }
      }

      renderer.render(scene, camera);
    }

    animar();

    const handleResize = () => {
      if (!container) return;
      camera.aspect = container.clientWidth / container.clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(container.clientWidth, container.clientHeight);
    };
    window.addEventListener("resize", handleResize);

    return () => {
      cancelAnimationFrame(animFrameId);
      window.removeEventListener("resize", handleResize);
      renderer.dispose();
    };
  }, [botActivo]);

  const nombreGuia = NOMBRES_GUIA[botActivo] || "Lucy";

  return (
    <aside className="stage-sidebar">
      <div className="vtuber-viewport">
        <div className="physics-grid-overlay" />
        <div className="physics-orbit-ring" />
        <div ref={mountRef} className="three-canvas-mount" />

        {/* Elementos ocultos para analisis de presencia y mirada */}
        {camaraActiva && (
          <>
            <video ref={videoRef} autoPlay playsInline muted style={{ display: "none" }} />
            <canvas ref={canvasVisionRef} width={160} height={120} style={{ display: "none" }} />
          </>
        )}

        {hablando && (
          <div className="speaking-pill">
            <span className="material-symbols-rounded">graphic_eq</span>
            {nombreGuia} hablando...
          </div>
        )}
      </div>

      <div className="telemetry-card">
        <div className="card-controls-bar">
          <div className="bot-selector" role="group" aria-label="Selector de guía">
            <button
              type="button"
              className={`bot-tab ${botActivo === "lucy" ? "active" : ""}`}
              onClick={() => onCambiarBot("lucy")}
            >
              <span className="material-symbols-rounded">face_3</span>
              Lucy
            </button>
            <button
              type="button"
              className={`bot-tab ${botActivo === "luuk" ? "active" : ""}`}
              onClick={() => onCambiarBot("luuk")}
            >
              <span className="material-symbols-rounded">face_6</span>
              Alejo
            </button>
          </div>

          <button
            type="button"
            className="btn-restart-icon"
            onClick={onReiniciar}
            title="Reiniciar conversación"
          >
            <span className="material-symbols-rounded">restart_alt</span>
            Reiniciar
          </button>
        </div>

        <div className="telemetry-rows">
          <div className="telemetry-row">
            <span className="telemetry-label">Guía virtual:</span>
            <span className="telemetry-value">{nombreGuia}</span>
          </div>
          <div className="telemetry-row">
            <span className="telemetry-label">Zona activa:</span>
            <span className="telemetry-value">{estadoMuseo.zona}</span>
          </div>
          <div className="telemetry-row">
            <span className="telemetry-label">Tema en memoria:</span>
            <span className="telemetry-value">{estadoMuseo.tema_actual}</span>
          </div>
          <div className="telemetry-row">
            <span className="telemetry-label">Turno actual:</span>
            <span className="telemetry-value">{estadoMuseo.turno}</span>
          </div>
        </div>
      </div>
    </aside>
  );
}