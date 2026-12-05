import React,{useCallback,useEffect,useState} from 'react';
import{createRoot}from'react-dom/client';
import './style.css';

function ActivityChart({activity=[]}){
  const width=760,height=220,pad=28;
  const max=Math.max(1,...activity.map(x=>x.calls));
  const points=activity.map((x,i)=>({x:pad+i*(width-pad*2)/Math.max(1,activity.length-1),y:height-pad-(x.calls/max)*(height-pad*2),...x}));
  const line=points.map((p,i)=>`${i?'L':'M'} ${p.x} ${p.y}`).join(' ');
  const flaggedLine=points.map((p,i)=>`${i?'L':'M'} ${p.x} ${height-pad-(p.flagged/max)*(height-pad*2)}`).join(' ');
  const area=points.length?`${line} L ${points.at(-1).x} ${height-pad} L ${points[0].x} ${height-pad} Z`:'';
  return <div className="activity-chart"><svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label="New calls in each five minute window during the last hour">
    {[0,1,2,3].map(i=>{const y=pad+i*(height-pad*2)/3;return <g key={i}><line x1={pad} x2={width-pad} y1={y} y2={y} className="gridline"/><text x="4" y={y+4} className="axis-label">{Math.round(max*(1-i/3))}</text></g>})}
    <path d={area} className="area-fill"/><path d={line} className="activity-line"/><path d={flaggedLine} className="flagged-line"/>
    {points.map((p,i)=><g key={p.time}><circle cx={p.x} cy={p.y} r="4" className="activity-dot"><title>{`${p.calls} calls, ${p.flagged} flagged`}</title></circle>{i%3===0&&<text x={p.x} y={height-3} textAnchor="middle" className="axis-label">{new Date(p.time).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'})}</text>}</g>)}
  </svg><div className="chart-legend"><span><i/> Calls / 5 min</span><span><i className="flagged-key"/> Flagged calls</span></div></div>
}

function App(){
  const[rows,setRows]=useState([]),[metrics,setMetrics]=useState({}),[severity,setSeverity]=useState(''),[invariant,setInvariant]=useState(''),[online,setOnline]=useState(false),[updated,setUpdated]=useState(null);
  const refresh=useCallback(async()=>{
    try{
      const q=new URLSearchParams();if(severity)q.set('severity',severity);if(invariant)q.set('invariant_id',invariant);
      const[metricResponse,reportResponse]=await Promise.all([fetch('/api/metrics',{cache:'no-store'}),fetch('/api/reports?'+q,{cache:'no-store'})]);
      if(!metricResponse.ok||!reportResponse.ok)throw new Error('API request failed');
      const[metricData,reportData]=await Promise.all([metricResponse.json(),reportResponse.json()]);
      setMetrics(metricData);setRows(reportData);setOnline(true);setUpdated(new Date());
    }catch{setOnline(false)}
  },[severity,invariant]);
  useEffect(()=>{refresh();const timer=setInterval(refresh,5000);return()=>clearInterval(timer)},[refresh]);
  const hits=rows.flatMap(r=>(r.violations||[]).map(v=>({...v,call_id:r.call_id,occurred_at:r.occurred_at})));
  const counts={};hits.forEach(v=>counts[v.invariant_id]=(counts[v.invariant_id]||0)+1);
  const recent=[...rows].slice(-6).reverse();
  const activity=metrics.activity||[];
  const windowCalls=activity.reduce((n,x)=>n+x.calls,0),windowFlagged=activity.reduce((n,x)=>n+x.flagged,0);
  return <main>
    <header className="topbar"><div><h1>VoiceGuard</h1><p className="muted">Real-time invariant and policy audit</p></div><div className={`connection ${online?'online':'offline'}`}><span className="pulse"/>{online?'Live · refreshing every 5 sec':'Connecting to API'}</div></header>
    <section className="stat-grid">
      <article className="stat-card"><span>Total audited calls</span><strong>{metrics.calls??'—'}</strong><small>All reports in this workspace</small></article>
      <article className="stat-card"><span>Flagged calls</span><strong>{metrics.flagged??'—'}</strong><small>Calls with policy findings</small></article>
      <article className="stat-card"><span>Findings</span><strong>{metrics.violations??'—'}</strong><small>Invariant violations detected</small></article>
      <article className="stat-card"><span>Last 60 minutes</span><strong>{windowCalls}</strong><small>{windowFlagged} flagged · live window</small></article>
    </section>
    <section className="card"><div className="section-heading"><div><h2>Live call activity</h2><p className="muted">New audits grouped into five-minute windows over the past hour</p></div><span className="refresh-time">{updated?`Updated ${updated.toLocaleTimeString()}`:'Waiting for data'}</span></div><ActivityChart activity={activity}/></section>
    <section className="card"><div className="filter-row"><label>Severity <select value={severity} onChange={e=>setSeverity(e.target.value)}><option value="">All severities</option>{['critical','high','medium'].map(x=><option key={x} value={x}>{x}</option>)}</select></label><label>Invariant <select value={invariant} onChange={e=>setInvariant(e.target.value)}><option value="">All invariants</option>{Array.from({length:10},(_,i)=><option key={i} value={'VG-'+String(i+1).padStart(2,'0')}>{'VG-'+String(i+1).padStart(2,'0')}</option>)}</select></label></div>
      <h2>Flags by invariant</h2><div className="chart">{Object.entries(counts).length?Object.entries(counts).map(([id,n])=><div className="chartrow" key={id}><span>{id}</span><div className="track"><div className="bar" style={{width:`${Math.max(3,n/Math.max(1,...Object.values(counts))*100)}%`}}/></div><span>{n}</span></div>):<p className="muted">No findings match these filters.</p>}</div>
      <h2>Eval precision / recall</h2><div className="chart">{Object.entries(metrics.benchmark?.per_invariant||{}).map(([id,m])=><div className="chartrow" key={id}><span>{id}</span><div className="track"><div className="bar" style={{width:`${m.recall*100}%`}}/></div><span>{Math.round(m.recall*100)}% recall</span><div className="track"><div className="bar precision" style={{width:`${m.precision*100}%`}}/></div><span>{Math.round(m.precision*100)}% precision</span></div>)}</div>
      <div className="section-heading table-heading"><h2>Violation findings</h2><span className="muted">Auto-refreshes with live audits</span></div><div className="table-wrap"><table><thead><tr><th>Call</th><th>Invariant</th><th>Severity</th><th>Confidence</th><th>Evidence</th></tr></thead><tbody>{hits.map((v,i)=><tr key={`${v.call_id}-${v.invariant_id}-${i}`}><td>{v.call_id}</td><td>{v.invariant_id}</td><td className={`severity ${v.severity}`}>{v.severity}</td><td>{Math.round(v.confidence*100)}%</td><td>{v.evidence}</td></tr>)}</tbody></table></div><p className="muted">{rows.length} reports · {hits.length} findings</p>
    </section>
    <section className="card"><div className="section-heading"><h2>Recent calls</h2><span className="muted">Latest six reports</span></div><div className="recent-list">{recent.map(r=><div className="recent-item" key={r.call_id}><span className={`status-dot ${r.status}`}/><strong>{r.call_id}</strong><span className="muted">{r.status==='flagged'?`${r.violations.length} finding${r.violations.length===1?'':'s'}`:'Clear'}</span><time>{r.occurred_at?new Date(r.occurred_at).toLocaleString():'Timestamp unavailable'}</time></div>)}</div></section>
  </main>
}
createRoot(document.getElementById('root')).render(<App/>);
