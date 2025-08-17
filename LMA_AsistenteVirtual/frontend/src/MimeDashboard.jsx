import React, { useEffect, useState, useCallback, useMemo } from "react";
import axios from "axios";

const MiniBoa = () => {
  const modos = useMemo(
    () => [
      "activo",
      "aprendizaje",
      "pregunta",
      "abrir_archivo",
      "agregar_correo",
      "suspension",
    ],
    []
  );

  const coloresModo = {
    activo: "#00ffcc",
    aprendizaje: "#00aaff",
    pregunta: "#ffcc00",
    abrir_archivo: "#ff6600",
    agregar_correo: "#cc00ff",
    suspension: "#ff0033",
    desconocido: "#888",
  };

  const [modoActual, setModoActual] = useState("desconocido");
  const [estadoMine, setEstadoMine] = useState("desconocido");
  const [tiempoActivo, setTiempoActivo] = useState("N/A");
  const [comandos, setComandos] = useState({});
  const [mensaje, setMensaje] = useState("");
  const [loadingComandos, setLoadingComandos] = useState(false);
  const [loadingModo, setLoadingModo] = useState(false);
  const [loadingEstado, setLoadingEstado] = useState(false);
  const [loadingTiempo, setLoadingTiempo] = useState(false);

  const obtenerModo = useCallback(async () => {
    setLoadingModo(true);
    try {
      const { data } = await axios.get("http://192.168.0.15:8000/modo");
      if (data.modo_actual && modos.includes(data.modo_actual)) {
        setModoActual(data.modo_actual);
      } else {
        setModoActual("desconocido");
      }
    } catch (err) {
      console.error("Error al obtener modo:", err);
      setModoActual("desconocido");
    } finally {
      setLoadingModo(false);
    }
  }, [modos]);

  const obtenerEstadoMine = useCallback(async () => {
    setLoadingEstado(true);
    try {
      const { data } = await axios.get("http://192.168.0.15:8000/estado-mine");
      setEstadoMine(data.estado || "desconocido");
    } catch (err) {
      console.error("Error al obtener estado mine:", err);
      setEstadoMine("desconocido");
    } finally {
      setLoadingEstado(false);
    }
  }, []);

  const obtenerTiempoActivo = useCallback(async () => {
    setLoadingTiempo(true);
    try {
      const { data } = await axios.get(
        "http://192.168.0.15:8000/estado/tiempo-activo"
      );
      setTiempoActivo(data.formato_legible || "N/A");
    } catch (err) {
      console.error("Error al obtener tiempo activo:", err);
      setTiempoActivo("N/A");
    } finally {
      setLoadingTiempo(false);
    }
  }, []);

  const obtenerComandos = useCallback(async () => {
    setLoadingComandos(true);
    try {
      const { data } = await axios.get("http://192.168.0.15:8000/comandos");
      const cmdsValidos = {};
      for (const [modo, lista] of Object.entries(data)) {
        cmdsValidos[modo] = Array.isArray(lista) ? lista : [];
      }
      setComandos(cmdsValidos);
    } catch (err) {
      console.error("Error al obtener comandos:", err);
      setComandos({});
    } finally {
      setLoadingComandos(false);
    }
  }, []);

  const refrescarTodo = useCallback(() => {
    obtenerModo();
    obtenerEstadoMine();
    obtenerTiempoActivo();
    obtenerComandos();
  }, [obtenerModo, obtenerEstadoMine, obtenerTiempoActivo, obtenerComandos]);

  useEffect(() => {
    refrescarTodo();
    const interval = setInterval(() => {
      refrescarTodo();
    }, 5000);
    return () => clearInterval(interval);
  }, [refrescarTodo]);

  const cambiarModo = async (modo) => {
    setMensaje("");
    try {
      const { data } = await axios.post(
        "http://192.168.0.15:8000/cambiar-modo",
        {
          modo,
        }
      );
      setMensaje(data.mensaje || "Modo cambiado");
      await obtenerModo();
    } catch (err) {
      console.error("Error al cambiar modo:", err);
      setMensaje("Error al cambiar modo");
    }
  };

  const iniciarMine = async () => {
    setMensaje("");
    try {
      const { data } = await axios.post("http://192.168.0.15/iniciar-mine");
      setMensaje(data.mensaje || "MINE iniciado");
      await obtenerEstadoMine();
    } catch (err) {
      console.error("Error al iniciar MINE:", err);
      setMensaje(`Error al iniciar MINE: ${err.message}`);
    }
  };

  const detenerMine = async () => {
    setMensaje("");
    try {
      const { data } = await axios.post("http://192.168.0.15/detener-mine");
      setMensaje(data.mensaje || "MINE detenido");
      await obtenerEstadoMine();
    } catch (err) {
      console.error("Error al detener MINE:", err);
      setMensaje(`Error al detener MINE: ${err.message}`);
    }
  };

  return (
    <div className="boa-container">
      <h1 className="boa-title">Panel LMA Jarvis</h1>

      <div className="boa-section">
        <h2>
          Modo Actual:{" "}
          <span style={{ color: coloresModo[modoActual] || "#fff" }}>
            {loadingModo ? "Cargando..." : modoActual.toUpperCase()}
          </span>
        </h2>
        <div className="boa-mode-buttons">
          {modos.map((modo) => (
            <button
              key={modo}
              onClick={() => cambiarModo(modo)}
              className="boa-button"
              style={{
                backgroundColor:
                  modo === modoActual ? coloresModo[modo] : "#111",
                borderColor: coloresModo[modo],
                cursor: modo === modoActual ? "default" : "pointer",
              }}
              disabled={modo === modoActual}
              title={modo === modoActual ? "Modo activo" : `Cambiar a ${modo}`}
            >
              {modo}
            </button>
          ))}
        </div>
      </div>

      <div className="boa-section">
        <h2>Control del Asistente</h2>
        <button className="boa-action" onClick={iniciarMine}>
          Iniciar MINE
        </button>
        <button className="boa-action" onClick={detenerMine}>
          Detener MINE
        </button>
        <p>
          Estado:{" "}
          <span
            style={{ color: estadoMine === "ejecutando" ? "#0f0" : "#f33" }}
          >
            {loadingEstado ? "Cargando..." : estadoMine}
          </span>
        </p>
        <p>Tiempo Activo: {loadingTiempo ? "Cargando..." : tiempoActivo}</p>
      </div>

      <div className="boa-section">
        <h2>Comandos por Modo</h2>
        <button onClick={obtenerComandos} className="boa-refresh">
          Actualizar Comandos
        </button>
        {loadingComandos && <p>Cargando comandos...</p>}
        {!loadingComandos && Object.entries(comandos).length === 0 && (
          <p>No hay comandos disponibles</p>
        )}
        {!loadingComandos &&
          Object.entries(comandos).map(([modo, lista]) => (
            <div key={modo}>
              <h3 style={{ color: coloresModo[modo] || "#fff" }}>
                {modo.toUpperCase()}
              </h3>
              {lista.length === 0 ? (
                <p>No hay comandos para este modo.</p>
              ) : (
                <ul>
                  {lista.map((cmd, i) => (
                    <li key={i}>{cmd}</li>
                  ))}
                </ul>
              )}
            </div>
          ))}
      </div>

      {mensaje && <p className="boa-message">{mensaje}</p>}
    </div>
  );
};

export default MiniBoa;
