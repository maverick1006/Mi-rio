export function Icon({ name, size = 24, ...props }) {
  const paths = {
    river: <><path d="M3 8q4-5 9 0t9 0M3 16q4-5 9 0t9 0" /></>,
    day: <><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1"/></>,
    drop: <path d="M12 3C9 8 5 11 5 15a7 7 0 0 0 14 0c0-4-4-7-7-12Z"/>,
    animal: <><path d="M5 8C0 2 9 1 9 6m6 0c0-5 9-4 4 2"/><ellipse cx="12" cy="14" rx="9" ry="8"/><path d="M8 12h.01M16 12h.01M10 17q2 2 4 0"/></>,
    family: <><rect x="5" y="10" width="14" height="11" rx="3"/><path d="M8 10V6a4 4 0 0 1 8 0v4m-4 5v2"/></>,
    star: <path d="m12 2 3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1Z"/>,
    arrow: <path d="M4 12h16m-6-6 6 6-6 6"/>,
    leaf: <><path d="M20 3C5 1 1 10 6 17S23 16 20 3ZM4 21 16 8"/></>,
    check: <path d="m5 12 4 4L19 6"/>,
  };
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>{paths[name] || paths.river}</svg>;
}

export function Vessel({ bottle = false, fraction = 1 }) {
  return <svg viewBox="0 0 100 112" className="vessel" aria-hidden="true">
    {bottle ? <>
      <rect x="34" y="5" width="32" height="15" rx="5" fill="#78aaa3"/>
      <path d="M37 20v11L24 45v52q0 9 10 9h32q10 0 10-9V45L63 31V20Z" fill="#e6f4f0" stroke="#609990" strokeWidth="2.5"/>
      <path d={`M29 ${98 - fraction * 46}q21-6 42 0V100H29Z`} fill="#a3d7ce"/>
      <rect x="29" y="60" width="42" height="25" rx="7" fill="#faf9ec"/><path d="M44 72q7-8 14 0" fill="none" stroke="#75aaa0" strokeWidth="3"/>
    </> : <>
      <path d="m20 23 8 72q1 11 12 11h20q11 0 12-11l8-72Z" fill="#e9f4ee" stroke="#74a9a4" strokeWidth="2.5"/>
      <path d={`M28 ${98 - fraction * 48}q22-7 44 0L67 99H33Z`} fill="#addbd3"/>
      <ellipse cx="50" cy="23" rx="30" ry="8" fill="#f8fcf6" stroke="#74a9a4" strokeWidth="2.5"/>
      <path d="m29 37 5 42" stroke="white" strokeWidth="5" strokeLinecap="round"/>
    </>}
  </svg>;
}

// Ilustraciones originales; la expresión nunca depende de registros o volumen.
export function AnimalArt({ animal = 'Chungungo' }) {
  const pudu = animal === 'Pudú';
  const monito = animal === 'Monito del monte';
  const fur = pudu ? '#b87a52' : monito ? '#8c8274' : '#95705a';
  return <svg viewBox="0 0 300 300" className="animal-art" role="img" aria-label={`${animal} sonriente y tranquilo`}>
    <ellipse cx="153" cy="262" rx="92" ry="15" fill="#3e7e70" opacity=".12"/>
    {monito ? <path d="M209 225c90 37 77-82 31-43" fill="none" stroke="#baa69b" strokeWidth="15" strokeLinecap="round"/> : <path d="M184 236q87 26 71-10l-48-37" fill={fur}/>}
    <ellipse cx="150" cy="204" rx="64" ry="61" fill={fur}/>
    <ellipse cx="150" cy="208" rx="42" ry="43" fill="#edcfaa"/>
    <ellipse cx="110" cy="253" rx="29" ry="14" fill={fur}/><ellipse cx="191" cy="253" rx="29" ry="14" fill={fur}/>
    {pudu ? <><ellipse cx="91" cy="73" rx="18" ry="40" fill={fur} transform="rotate(-28 91 73)"/><ellipse cx="209" cy="73" rx="18" ry="40" fill={fur} transform="rotate(28 209 73)"/><path d="m126 60-4-26m5 13-13-6m60 19 4-26m-5 13 13-6" stroke="#765540" strokeWidth="7" strokeLinecap="round"/></> : <>
      <circle cx="91" cy="92" r={monito ? 29 : 22} fill={fur}/><circle cx="209" cy="92" r={monito ? 29 : 22} fill={fur}/>
      <circle cx="91" cy="92" r="13" fill="#d9b3a0"/><circle cx="209" cy="92" r="13" fill="#d9b3a0"/>
    </>}
    <ellipse cx="150" cy="133" rx="76" ry="65" fill={fur}/>
    <path d="M91 137q10-28 34-13 25 17 50 0 24-15 34 13 4 47-59 49-63-2-59-49Z" fill="#f3ddbb"/>
    {monito && <><ellipse cx="118" cy="126" rx="18" ry="21" fill="#50473f"/><ellipse cx="182" cy="126" rx="18" ry="21" fill="#50473f"/></>}
    <ellipse cx="118" cy="126" rx="9" ry="12" fill="#332e2c"/><ellipse cx="182" cy="126" rx="9" ry="12" fill="#332e2c"/>
    <circle cx="120" cy="123" r="3" fill="white"/><circle cx="184" cy="123" r="3" fill="white"/>
    <ellipse cx="102" cy="146" rx="10" ry="5" fill="#e1a38b" opacity=".7"/><ellipse cx="198" cy="146" rx="10" ry="5" fill="#e1a38b" opacity=".7"/>
    <path d="M141 143q9-6 18 0-1 10-9 11-8-1-9-11" fill="#483a32"/>
    <path d="M150 154v5m-12-1q12 15 24 0" fill="none" stroke="#6b5142" strokeWidth="3" strokeLinecap="round"/>
    {!pudu && <path d="m105 154-26-5m26 12-27 3m117-10 26-5m-26 12 27 3" stroke="#8a7058" strokeWidth="2" strokeLinecap="round"/>}
    <ellipse cx="100" cy="202" rx="17" ry="32" fill={fur} transform="rotate(-28 100 202)"/>
    <ellipse cx="200" cy="202" rx="17" ry="32" fill={fur} transform="rotate(28 200 202)"/>
    <path d="M136 216q7-25 19-24 17 8 7 25-13 9-26-1Z" fill="#659581"/><path d="m143 218 12-19" stroke="#d9e9be" strokeWidth="2"/>
  </svg>;
}

export default function Scene({ animal, small = false }) {
  return <div className={`scene ${small ? 'scene-small' : ''}`}>
    <svg viewBox="0 0 900 470" preserveAspectRatio="xMidYMax slice" className="landscape" aria-hidden="true">
      <rect width="900" height="470" fill="#dff6e5"/>
      <circle cx="705" cy="90" r="46" fill="#ffdf7f"/>
      <path d="M0 190Q150 20 320 180T640 150T930 160V470H0" fill="#b5dfb4"/>
      <path d="M0 235Q180 95 350 225T660 210T920 235V470H0" fill="#8fc897"/>
      <path d="M0 320Q150 233 330 300T640 275T900 310V470H0" fill="#c2e6a9"/>
      <path d="M0 358Q195 283 390 340T900 319V470H0Z" fill="#94d9cf"/>
      <path d="M0 419Q180 354 381 401T900 385V470H0Z" fill="#65bdb5"/>
      <g fill="#397e61"><path d="m75 300 39-129 42 129Zm-55 25 34-96 33 96Zm716-35 40-142 48 142Zm65 21 37-107 35 107Z"/></g>
      <g fill="#6fa877"><ellipse cx="56" cy="344" rx="94" ry="40"/><ellipse cx="857" cy="339" rx="103" ry="45"/></g>
      <g stroke="#62907a" strokeWidth="4" fill="none" strokeLinecap="round"><path d="m97 391 1-53m0 30-16-15m17 2 13-15M815 385v-49m0 26 16-13m-16-2-11-9"/></g>
      <g fill="#ffdf7f"><circle cx="76" cy="381" r="5"/><circle cx="128" cy="368" r="4"/><circle cx="789" cy="375" r="5"/></g>
      <g className="river-waves" stroke="#dceee3" strokeWidth="3" fill="none" strokeLinecap="round" opacity=".75"><path d="M130 420q24 9 48 0m465-26q24 9 48 0M293 450q30 8 60 0m371-5q23 7 46 0"/></g>
      <g fill="#fffdf3" opacity=".65"><ellipse cx="210" cy="83" rx="47" ry="10"/><ellipse cx="185" cy="78" rx="23" ry="13"/><ellipse cx="498" cy="120" rx="35" ry="8"/></g>
    </svg>
    <div className="companion"><AnimalArt animal={animal}/></div>
    <span className="scene-note"><span className="status-dot"/> Aquí, contigo. Sin prisa.</span>
  </div>;
}
