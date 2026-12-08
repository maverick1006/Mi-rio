import FamilyExchange from './FamilyExchange.jsx';
import { useEffect, useRef, useState } from 'react';
import { api } from './api.js';
import { createReminders } from './reminders.js';
import Scene, { AnimalArt, Icon, Vessel } from './components/Scene.jsx';
import ClickSpark from './components/react-bits/ClickSpark.jsx';
import FadeContent from './components/react-bits/FadeContent.jsx';

const views = [['day', 'Mi día', 'day'], ['register', 'Registrar agua', 'drop'],
  ['animal', 'Mi animal', 'animal'], ['family', 'Resumen familiar', 'family']];
const secret = { name: 'clave', label: 'Frase secreta del tutor', type: 'password', minLength: 12, maxLength: 128 };
const noRecords = 'Sin registros no significa que no hayas bebido agua. Solo muestra lo que anotaste aquí.';
const dateLabel = value => new Date(`${value}T12:00:00`).toLocaleDateString('es-CL', { day: 'numeric', month: 'short' });

function Dialog({ config, busy, error, onClose, onSubmit }) {
  const ref = useRef(null);
  useEffect(() => {
    const el = ref.current;
    el.showModal();
    return () => { el.close(); };
  }, []);
  return <dialog ref={ref} className="form-dialog" aria-labelledby="dialog-title" onCancel={event => { event.preventDefault(); if (!busy) onClose(); }}>
    <form onSubmit={async event => {
      event.preventDefault();
      const form = event.currentTarget;
      const values = Object.fromEntries(new FormData(form));
      // Vaciar de inmediato los campos secretos. No se conservan entre acciones.
      for (const input of form.querySelectorAll('input[type=password]')) input.value = '';
      await onSubmit(values);
    }}>
      <span className="eyebrow">UN MOMENTO EN FAMILIA</span>
      <h2 id="dialog-title">{config.title}</h2>
      <p className="muted">{config.description || 'La frase se comprueba en este equipo para esta acción.'}</p>
      {config.fields.map(field => <label className={field.type === 'checkbox' ? 'check-field' : 'field'} key={field.name}>
        {field.type !== 'checkbox' && <span>{field.label}</span>}
        {field.options ? <select name={field.name} defaultValue={field.value} required>{field.options.map(value => <option key={value}>{value}</option>)}</select> :
          <input name={field.name} type={field.type || 'text'} min={field.min} max={field.max} step={field.type === 'number' ? 1 : undefined}
            minLength={field.minLength} maxLength={field.maxLength} defaultValue={field.value}
            autoComplete={field.type === 'password' ? 'off' : undefined} required={field.required !== false} />}
        {field.type === 'checkbox' && <span>{field.label}</span>}
      </label>)}
      {error && <p className="error" role="alert">{error}</p>}
      <div className="dialog-actions"><button type="button" className="secondary" onClick={onClose} disabled={busy}>Cancelar</button>
        <button className={config.danger ? 'danger' : 'primary'} disabled={busy}>{busy ? 'Un momento…' : config.confirm || 'Confirmar'}</button></div>
    </form>
  </dialog>;
}

function Week({ days }) {
  return <ul className="week-list">{days.map(day => <li key={day.fecha}><span>{dateLabel(day.fecha)}</span><strong>{day.resumen}</strong></li>)}</ul>;
}

function Celebration({ enabled }) {
  const spark = useRef(null);
  useEffect(() => { if (enabled) spark.current?.spark(); }, [enabled]);
  return <ClickSpark ref={spark} disabled={!enabled} shape="star" sparkColor={['#bd9141', '#6c9b7d']} sparkCount={7} sparkRadius={46} duration={750}>
    <div className="game-success"><Icon name="star" size={30}/><div><strong>¡Una estrella por aprender!</strong><p>250 + 250 = 500 ml. La estrella es del juego.</p></div></div>
  </ClickSpark>;
}

export default function App() {
  const [home, setHome] = useState(null);
  const [pid, setPid] = useState(null);
  const [data, setData] = useState(null);
  const [view, setView] = useState('day');
  const [vessel, setVessel] = useState(null);
  const [tutorMode, setTutorMode] = useState(false);
  const [family, setFamily] = useState(null);
  const [dialog, setDialog] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [sober, setSober] = useState(false);
  const [paused, setPaused] = useState(false);
  const [reduced, setReduced] = useState(() => window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  const [won, setWon] = useState(false);
  const busyRef = useRef(false);
  const generation = useRef(0);
  const privateGeneration = useRef(0);
  const reminders = useRef(null);
  const animate = !sober && !paused && !reduced;
  const profile = data?.perfil;

  useEffect(() => {
    const media = window.matchMedia('(prefers-reduced-motion: reduce)');
    const update = () => setReduced(media.matches);
    media.addEventListener('change', update);
    reminders.current = createReminders({ notify: () => setNotice('Puedes revisar tu registro cuando quieras.'),
      allowed: async id => (await api('/estado')).perfiles.some(p => p.id === id) });
    return () => { media.removeEventListener('change', update); reminders.current.clear(); };
  }, []);

  useEffect(() => {
    let active = true;
    const refresh = async () => {
      if (busyRef.current) return;
      const current = ++generation.current;
      try {
        const nextHome = await api('/estado');
        const exists = pid && nextHome.perfiles.some(p => p.id === pid);
        const next = exists ? await api(`/perfiles/${pid}`) : null;
        if (!active || current !== generation.current || busyRef.current) return;
        setHome(nextHome);
        setData(next);
        if (pid && !exists) { setPid(null); setFamily(null); setView('day'); setNotice('Este perfil ya no está disponible.'); }
      } catch (e) { if (active && current === generation.current) setError(e.message); }
    };
    refresh();
    const timer = setInterval(refresh, 15000);
    window.addEventListener('focus', refresh);
    return () => { active = false; clearInterval(timer); window.removeEventListener('focus', refresh); };
  }, [pid]);

  // No dejar resúmenes del tutor visibles al cambiar de pestaña o tras 2 minutos.
  useEffect(() => {
    const lock = () => { ++privateGeneration.current; setFamily(null); setTutorMode(false); setVessel(null); setDialog(null); setView('day'); };
    const timer = family || tutorMode ? setTimeout(lock, 120000) : null;
    const hide = () => { if (document.hidden) lock(); };
    document.addEventListener('visibilitychange', hide);
    return () => { clearTimeout(timer); document.removeEventListener('visibilitychange', hide); };
  }, [family, tutorMode]);

  // Una respuesta tardía nunca vuelve a abrir un resumen que se ha bloqueado.
  async function refreshFamily(values, current = privateGeneration.current) {
    const result = await api('/tutor/resumen', values);
    if (current === privateGeneration.current && !document.hidden) setFamily(result.perfiles);
  }

  async function act(work) {
    if (busyRef.current) return false;
    busyRef.current = true;
    ++generation.current;
    setBusy(true); setError('');
    try { await work(); return true; }
    catch (e) { setError(e.message); return false; }
    finally { busyRef.current = false; setBusy(false); }
  }

  function open(config) { setError(''); setDialog(config); }
  function selectProfile(id) {
    ++privateGeneration.current;
    setPid(id); setData(null); setView('day'); setVessel(null); setFamily(null); setTutorMode(false); setWon(false); setNotice('');
    setSober(home?.perfiles.find(p => p.id === id)?.tipo === 'Adolescente');
  }
  function navigate(next) {
    ++privateGeneration.current;
    setView(next); setVessel(null); setFamily(null); setTutorMode(false); setWon(false); setError('');
    document.getElementById('contenido')?.focus({ preventScroll: true });
    window.scrollTo({ top: 0, behavior: 'instant' });
  }
  function createProfile() {
    open({ title: 'Un nuevo compañero de río', confirm: 'Crear perfil', fields: [secret,
      { name: 'nombre', label: 'Apodo (sin nombre completo)', maxLength: 24 },
      { name: 'tipo', label: 'Vista inicial', options: ['Infantil', 'Adolescente'] },
      { name: 'autorizado', type: 'checkbox', label: 'Como tutor autorizo guardar este perfil y compartirlo en este dispositivo.' }],
    description: 'Los perfiles activos y sus registros son visibles para quien abra Mi Río en este equipo. Puedes retirar el permiso o borrar el perfil.',
    submit: async values => {
      const next = await api('/perfiles', { ...values, autorizado: values.autorizado === 'on' });
      setHome(await api('/estado')); setPid(next.perfil.id); setData(next); setView('day'); setFamily(null);
      setSober(next.perfil.tipo === 'Adolescente');
    } });
  }
  function setup() {
    open({ title: 'Bienvenidos a Mi Río', confirm: 'Configurar tutor',
      description: 'Elige una frase de 12 a 128 caracteres y guárdala en un lugar seguro. No hay recuperación por correo.',
      fields: [secret, { ...secret, name: 'confirmacion', label: 'Repite la frase secreta' }],
      submit: async values => {
        if (values.clave !== values.confirmacion) throw new Error('Las frases no coinciden.');
        await api('/tutor/iniciar', { clave: values.clave }); setHome(await api('/estado'));
      } });
  }
  function unlockFamily() {
    open({ title: 'Entrar al resumen familiar', fields: [secret], confirm: 'Ver resumen',
      submit: refreshFamily });
  }
  async function save(part, clave) {
    const next = await api(`/perfiles/${pid}/registros`, { recipiente: vessel.id, parte: part,
      capacidad_vista: vessel.ml, ...(clave ? { clave } : {}) });
    setData(next); setVessel(null); setTutorMode(false); setView('day'); setNotice('Registro guardado. Puedes deshacerlo o corregirlo.');
  }
  function register(part) {
    if (tutorMode) open({ title: 'Registrar como tutor', fields: [secret], confirm: 'Guardar registro', submit: values => save(part, values.clave) });
    else act(() => save(part));
  }
  function edit(record, remove = false) {
    const protectedEntry = record.autor === 'Tutor' || record.editor === 'Tutor';
    if (remove && !protectedEntry) {
      act(async () => { setData(await api(`/perfiles/${pid}/registros/${record.id}`, { ml: null })); setNotice('Registro deshecho.'); });
      return;
    }
    open({ title: remove ? 'Deshacer registro del tutor' : 'Corregir cantidad', confirm: remove ? 'Deshacer' : 'Guardar corrección',
      description: 'Cambia únicamente esta entrada de hoy. El recipiente conserva su capacidad.',
      fields: [...(remove ? [] : [{ name: 'ml', label: 'Cantidad correcta en ml enteros', type: 'number', min: 1, max: 3000 }]), ...(protectedEntry ? [secret] : [])],
      submit: async values => { setData(await api(`/perfiles/${pid}/registros/${record.id}`, { ml: remove ? null : Number(values.ml), ...(protectedEntry ? { clave: values.clave } : {}) })); setNotice(remove ? 'Registro deshecho.' : 'Cantidad corregida.'); } });
  }
  function permission(p, action) {
    open({ title: `${action} · ${p.nombre}`, danger: action === 'Borrar', confirm: action, fields: [secret],
      description: action === 'Borrar' ? 'Se eliminarán definitivamente el perfil, los recipientes y sus registros.' : action === 'Autorizar' ? 'El perfil volverá a estar disponible para todos en este dispositivo.' : 'El perfil se ocultará y sus datos se conservarán hasta reautorizar o borrar.',
      submit: async values => {
        const current = privateGeneration.current;
        await api(`/perfiles/${p.id}/permiso`, { ...values, accion: action });
        reminders.current.set(p.id, 0); setHome(await api('/estado'));
        await refreshFamily(values, current);
        if (pid === p.id && action !== 'Autorizar') { setPid(null); setData(null); }
      } });
  }
  function configure(p) {
    open({ title: `Recipientes de ${p.nombre}`, confirm: 'Guardar capacidad', fields: [secret,
      { name: 'nombre', label: 'Nombre nuevo o exacto del recipiente', maxLength: 24 },
      { name: 'ml', label: 'Capacidad en ml', type: 'number', min: 1, max: 3000 }],
      description: 'Por ejemplo, Mi vaso. Los registros anteriores no cambian.',
      submit: async values => {
        const current = privateGeneration.current;
        const next = await api(`/perfiles/${p.id}/recipientes`, { ...values, ml: Number(values.ml) });
        if (pid === p.id) setData(next);
        await refreshFamily({ clave: values.clave }, current);
      } });
  }
  function remind() {
    open({ title: 'Un aviso, a tu ritmo', confirm: 'Guardar aviso', description: 'Solo mientras esta pestaña siga abierta. No es una meta de consumo. Un nuevo aviso reemplaza al anterior; 0 lo cancela.',
      fields: [{ name: 'minutos', label: 'Minutos hasta el aviso (0 para cancelar)', type: 'number', min: 0, max: 720 }],
      submit: async values => { reminders.current.set(pid, Number(values.minutos)); setNotice(Number(values.minutos) ? 'Aviso programado para esta pestaña.' : 'Aviso cancelado.'); } });
  }

  const picker = <section className="card register-card">
    <div className="section-heading"><div><span className="eyebrow">{vessel ? 'PASO 2 DE 2' : 'ASÍ DE SIMPLE'}</span><h2>{vessel ? '¿Qué parte quieres anotar?' : 'Tu agua, en dos toques'}</h2></div><Icon name="drop" size={25}/></div>
    <p className="muted">{vessel ? `${vessel.nombre} · ${vessel.ml} ml${tutorMode ? ' · Registro como Tutor' : ''}` : 'Elige tu recipiente. Después, la cantidad.'}</p>
    {vessel ? <><div className="fractions">{vessel.partes.map(part => <button className="fraction" key={part.nombre} disabled={busy} onClick={() => register(part.nombre)}><strong>{part.nombre}</strong><span>{part.volumen}</span></button>)}</div><button className="text-button" onClick={() => setVessel(null)} disabled={busy}>← Cambiar recipiente</button></> :
      <ClickSpark disabled={!animate} shape="dot" sparkColor="#68a69a" sparkSize={5} sparkCount={5} sparkRadius={18} duration={300}>
        <div className="vessels">{data?.recipientes.map((r, index) => <button className="vessel-card" key={r.id} disabled={busy} onClick={() => setVessel(r)}><Vessel bottle={index % 2 === 1}/><strong>{r.nombre}</strong><span>{r.ml} ml</span><span className="vessel-plus" aria-hidden="true">+</span></button>)}</div>
      </ClickSpark>}
  </section>;

  return <div className={`app ${sober ? 'sober' : ''} ${!animate ? 'still' : ''}`}>
    <a className="skip-link" href="#contenido">Ir al contenido</a>
    <header className="site-header"><a className="brand" href="#" onClick={event => { event.preventDefault(); navigate('day'); }}><span className="brand-mark"><Icon name="river" size={27}/></span><span>mi río<small>PEQUEÑOS MOMENTOS, A TU RITMO</small></span></a>
      <div className="header-actions"><span className="local-tag"><span className="status-dot"/>{home?.demo ? 'Modo prueba · sin guardar' : 'Solo en este equipo'}</span>
        {home?.perfiles.length > 0 && <label className="profile-select"><span className="sr-only">Perfil activo</span><select aria-label="Perfil activo" value={pid || ''} disabled={busy} onChange={event => selectProfile(Number(event.target.value) || null)}><option value="">Elegir perfil</option>{home.perfiles.map(p => <option key={p.id} value={p.id}>{p.nombre}</option>)}</select></label>}
      </div>
    </header>
    <div className="page-shell">
      <nav className="main-nav" aria-label="Vistas principales">{views.map(([id, label, icon]) => <button key={id} aria-current={view === id ? 'page' : undefined} disabled={busy || (!pid && id !== 'day' && id !== 'family')} onClick={() => navigate(id)}><Icon name={icon} size={20}/><span>{label}</span></button>)}</nav>
      <div className="preferences"><label><input type="checkbox" checked={sober} onChange={e => setSober(e.target.checked)}/> Vista sobria</label><button onClick={() => setPaused(!paused)} aria-pressed={paused}>{paused ? 'Activar animaciones' : 'Pausar animaciones'}</button></div>
      {error && !dialog && <div className="error" role="alert">{error}<button className="text-button" onClick={() => { setError(''); act(async () => { setHome(await api('/estado')); if (pid) setData(await api(`/perfiles/${pid}`)); }); }}>Actualizar</button></div>}
      <div className="notice" role="status" aria-live="polite">{notice}</div>
      <main id="contenido" tabIndex="-1" aria-busy={busy}>
        {!home ? <section className="card loading"><Icon name="river" size={40}/><h1>Preparando tu rincón del río…</h1><p>Conectando con Mi Río en este equipo.</p></section> :
          <FadeContent key={`${view}-${pid}`} trigger="mount" duration={animate ? .25 : .01} initialOpacity={animate ? 0 : 1}>
            {view === 'family' ? <>
              <div className="page-heading"><span className="eyebrow">UN ESPACIO PARA ACOMPAÑAR</span><h1>Resumen familiar</h1><p>Hoy y los seis días anteriores. Sin metas ni comparaciones.</p></div>
              {!home.iniciado ? <section className="card gate"><Icon name="family" size={40}/><h2>Empecemos con un adulto</h2><p>Configura la frase secreta del tutor para crear los perfiles.</p><button className="primary" onClick={setup}>Configurar tutor</button></section> : !family ? <section className="card gate"><span className="gate-icon"><Icon name="family" size={32}/></span><h2>Un momento en familia</h2><p>La frase del tutor protege los permisos, las capacidades y este resumen.</p><button className="primary" onClick={unlockFamily}>Entrar con frase secreta</button></section> : <>
                <div className="family-tools"><p className="muted">{noRecords}</p><button className="secondary" onClick={createProfile}>Crear perfil</button><button className="text-button" onClick={() => setFamily(null)}>Cerrar resumen</button></div>
                {import.meta.env.MODE === 'mobile' && <FamilyExchange/>}
                {!family.length && <section className="card"><h2>Tu familia empieza aquí</h2><p>Crea un perfil con un apodo y autorización del tutor.</p></section>}
                <div className="family-grid">{family.map(item => <section className="card" key={item.perfil.id}><div className="section-heading"><h2>{item.perfil.nombre}</h2><span className="pill">{item.perfil.tipo}</span></div>{item.perfil.activo ? <><Week days={item.semana}/><div className="flex flex-wrap gap-2 mt-5"><button className="secondary" onClick={() => { setPid(item.perfil.id); setData(item); setView('register'); setVessel(null); setTutorMode(true); setFamily(null); setSober(item.perfil.tipo === 'Adolescente'); }}>Registrar como tutor</button><button className="secondary" onClick={() => configure(item.perfil)}>Ajustar recipientes</button></div></> : <p className="empty-note">Permiso retirado · datos conservados.</p>}<div className="flex flex-wrap gap-4 mt-5"><button className="text-button" onClick={() => permission(item.perfil, item.perfil.activo ? 'Retirar permiso' : 'Autorizar')}>{item.perfil.activo ? 'Retirar permiso' : 'Autorizar'}</button><button className="text-button destructive" onClick={() => permission(item.perfil, 'Borrar')}>Borrar perfil</button></div></section>)}</div>
              </>}
            </> : !pid ? <div className="welcome-grid"><section><span className="eyebrow">BIENVENIDOS A MI RÍO</span><h1>Un pequeño momento<br/>para ti.</h1><p className="welcome-copy">Anota tu agua, descubre nuestra fauna y aprende jugando. Cada día, a tu ritmo.</p>{!sober && <Scene animal="Chungungo"/>}</section><section className="card welcome-card"><span className="gate-icon"><Icon name="leaf" size={30}/></span><h2>Hagamos de este río<br/>un lugar tuyo.</h2><p>Sin cuentas en internet. Sin metas de agua. Con espacio para aprender.</p>{!home.iniciado ? <button className="primary" onClick={setup}>Comenzar con un adulto <Icon name="arrow" size={18}/></button> : <><div className="profile-buttons">{home.perfiles.map(p => <button className="secondary" key={p.id} onClick={() => selectProfile(p.id)}>{p.nombre}<Icon name="arrow" size={18}/></button>)}</div><button className="primary" onClick={createProfile}>Crear perfil con un adulto</button></>}<small>Usa apodos ficticios mientras pruebas el prototipo.</small></section></div> : !data ? <section className="card loading"><h1>Abriendo tu día…</h1></section> : <>
              <div className="page-heading"><span className="eyebrow">{view === 'animal' ? 'APRENDER TAMBIÉN ES UNA AVENTURA' : `${dateLabel(data.fecha)} · UN DÍA A TU RITMO`}</span><h1>{view === 'animal' ? 'Un amigo del sur.' : view === 'register' ? 'Un sorbo, un registro.' : `Hola, ${profile.nombre}.`}</h1><p>{view === 'animal' ? 'Siempre está bien. Siempre está contigo.' : view === 'register' ? 'Anota lo que tomaste, sin objetivos ni apuros.' : 'Qué bueno encontrarnos junto al río.'}</p></div>
              {view === 'day' && <><div className="day-grid"><section className="hero-card">{!sober ? <Scene animal={profile.animal}/> : <div className="sober-hero"><Icon name="river" size={44}/><h2>Tu registro, a tu ritmo.</h2><p>Anotar agua es opcional. No hay una meta diaria.</p></div>}<div className="hero-caption"><span><strong>{profile.animal}</strong><small>Tu compañero de aventuras</small></span><span className="pill"><Icon name="leaf" size={15}/> Fauna chilena</span></div></section><section className="card today-card"><span className="circle-icon"><Icon name="drop" size={28}/></span><span className="eyebrow">¿CUÁNTA AGUA HE REGISTRADO HOY?</span><h2 className="daily-total">{data.resumen}</h2><p>{data.total === null ? noRecords : 'Esto es lo que has anotado hoy. No es una meta de consumo.'}</p><span className="small-divider"/><span className="muted text-sm">Un registro cuenta una parte de tu día,<br/>no toda tu historia.</span></section></div><div className="below-grid">{picker}<section className="card learning-card"><span className="eyebrow">UN RATITO PARA DESCUBRIR</span><span className="learning-star"><Icon name="star" size={37}/></span><h2>¿Jugamos con las medidas?</h2><p>Tu estrella se gana aprendiendo.<br/>No necesitas beber para jugar.</p><button className="text-button" onClick={() => navigate('animal')}>Vamos a explorar <Icon name="arrow" size={18}/></button></section></div></>}
              {view === 'register' && <div className="register-layout">{picker}<aside className="card soft-card"><Icon name="drop" size={35}/><h2>{tutorMode ? 'Estás registrando como tutor' : 'Solo lo que tú anotas'}</h2><p>{tutorMode ? 'Al guardar se pedirá la frase secreta. La entrada llevará la etiqueta Tutor.' : 'Elige el recipiente y luego una fracción. Puedes corregir o deshacer una entrada de hoy.'}</p><p className="muted">{noRecords}</p></aside></div>}
              {view === 'animal' && <div className="animal-grid"><section className="card animal-card">{!sober && <AnimalArt animal={profile.animal}/>}<h2>{profile.animal}</h2><p>{home.fauna[profile.animal]}</p><div className="animal-options">{Object.keys(home.fauna).map(name => <button className={name === profile.animal ? 'animal-choice selected' : 'animal-choice'} key={name} aria-pressed={name === profile.animal} disabled={busy} onClick={() => act(async () => setData(await api(`/perfiles/${pid}/animal`, { animal: name })))}>{name}</button>)}</div><p className="muted text-sm">Tu animal nunca se enferma ni se entristece por tus registros.</p></section><section className="card game-card"><span className="pill"><Icon name="star" size={16}/> {profile.logro ? 'Estrella de medidas conseguida' : 'EXPLORADORES DE MEDIDAS'}</span><h2>Dos mitades,<br/>una botella.</h2><p>¿Cuántos ml son la mitad de 500 ml?</p><div className="game-vessel"><Vessel bottle fraction={.5}/><span>500 ml<br/><small>¿Y la mitad?</small></span></div><form onSubmit={e => { e.preventDefault(); const respuesta = Number(new FormData(e.currentTarget).get('respuesta')); act(async () => { const result = await api(`/perfiles/${pid}/juego`, { respuesta }); setData(result.estado); setWon(result.acierto); setNotice(result.acierto ? '¡250 + 250 = 500! Una estrella por aprender.' : 'Prueba otra vez: dos partes iguales juntas suman 500 ml.'); }); }}><label className="field"><span>Tu respuesta en ml</span><input name="respuesta" type="number" min="0" max="3000" step="1" required/></label><button className="primary" disabled={busy}>Comprobar mi respuesta</button></form>{won && <Celebration enabled={animate}/>}<p className="muted text-sm">La estrella depende solo del juego. No necesitas beber ni registrar agua para conseguirla.</p></section></div>}
              {(view === 'day' || view === 'register') && <section className="card history"><div className="section-heading"><div><span className="eyebrow">LO QUE ANOTASTE</span><h2>Los momentos de hoy</h2></div><span className="pill">{data.registros.length} {data.registros.length === 1 ? 'registro' : 'registros'}</span></div>{!data.registros.length ? <p className="empty-note">Sin registros · Cuando anotes agua, aparecerá aquí.</p> : <ul className="records">{data.registros.map(r => <li key={r.id}><span className="record-icon"><Icon name="drop"/></span><div className="record-copy"><strong>{r.volumen}</strong><span>{r.origen}</span><small>{r.autor}{r.editor ? ` · corregido por ${r.editor}` : ''}</small></div><div className="record-actions"><button className="text-button" disabled={busy} onClick={() => edit(r)}>Corregir cantidad</button><button className="text-button" disabled={busy} onClick={() => edit(r, true)}>Deshacer</button></div></li>)}</ul>}<details><summary>Mis últimos siete días</summary><Week days={data.semana}/><p className="muted text-sm">{noRecords}</p></details>{(profile.tipo === 'Adolescente' || sober) && <button className="secondary mt-4" onClick={remind}>Programar o cancelar aviso</button>}</section>}
            </>}
          </FadeContent>}
      </main>
      <footer className="page-footer"><Icon name="leaf" size={16}/><span>Un río de pequeños momentos. Sin prisa, sin comparaciones.</span><span>Mi Río · prototipo local</span></footer>
    </div>
    {data && view !== 'family' && <aside className="day-dock" aria-label="Resumen de hoy"><span className="dock-icon"><Icon name="drop"/></span><div><small>HOY, EN TU RÍO</small><strong>{data.resumen}</strong></div><button className="primary" onClick={() => navigate('register')} disabled={busy}>Registrar agua <span aria-hidden="true">+</span></button></aside>}
    {dialog && <Dialog config={dialog} busy={busy} error={error} onClose={() => { setDialog(null); setError(''); }} onSubmit={async values => { if (await act(() => dialog.submit(values))) setDialog(null); }}/ >}
  </div>;
}
