import { useState, useRef, useEffect } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { Camera, Moon, Sun, Truck, Car, Bike, User, Zap, Gauge, Video, StopCircle, AlertTriangle, Flame, ShieldAlert, Activity, MapPin } from 'lucide-react';
import './App.css'

function App() {
  const [theme, setTheme] = useState('dark');
  const [stats, setStats] = useState({ 
    cumulative: { person: 0, two_wheeler: 0, car: 0, heavy: 0 },
    current: { person: 0, two_wheeler: 0, car: 0, heavy: 0 },
    congestion: "FREE FLOW",
    score: 0,
    incidents: { fire: false, collision: false, fight: false }
  });
  const [image, setImage] = useState(null);
  const [processing, setProcessing] = useState(false);
  const [speed, setSpeed] = useState(1.0); 
  const [isLive, setIsLive] = useState(false);
  
  const ws = useRef(null);
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const animationRef = useRef(null);
  const lastFrameTime = useRef(0);
  const streamRef = useRef(null);
  
  const TARGET_FPS = 18;
  const FRAME_INTERVAL = 1000 / TARGET_FPS;

  // ... (Logic remains identical to preserve function, only UI jsx structure changes slightly) ...
  useEffect(() => { document.body.className = theme; }, [theme]);
  useEffect(() => {
    if (videoRef.current && !isLive) videoRef.current.playbackRate = speed;
  }, [speed, isLive]);
  useEffect(() => {
    ws.current = new WebSocket("ws://localhost:8000/ws/video");
    ws.current.onmessage = (e) => {
      const data = JSON.parse(e.data);
      setImage(data.image);
      setStats(data.stats);
    };
    return () => {
      if(ws.current) ws.current.close();
      cancelAnimationFrame(animationRef.current);
      stopCamera();
    }
  }, []);
  const processFrame = (timestamp) => {
    if (!lastFrameTime.current) lastFrameTime.current = timestamp;
    const elapsed = timestamp - lastFrameTime.current;
    if (elapsed > FRAME_INTERVAL) {
        if (processing && videoRef.current && ws.current && ws.current.readyState === 1) {
            if (!isLive && (videoRef.current.paused || videoRef.current.ended)) {
                videoRef.current.play().catch(e => console.log("Play error", e));
            }
            if (ws.current.bufferedAmount === 0) {
                const canvas = canvasRef.current;
                const video = videoRef.current;
                if (video.videoWidth > 0) {
                    canvas.width = video.videoWidth;
                    canvas.height = video.videoHeight;
                    canvas.getContext('2d').drawImage(video, 0, 0);
                    ws.current.send(canvas.toDataURL('image/jpeg', 0.5));
                }
            }
        }
        lastFrameTime.current = timestamp;
    }
    animationRef.current = requestAnimationFrame(processFrame);
  };
  useEffect(() => { if (processing) animationRef.current = requestAnimationFrame(processFrame); }, [processing]);
  
  const handleUpload = (e) => {
    stopCamera();
    const file = e.target.files[0];
    if (file) {
        const url = URL.createObjectURL(file);
        videoRef.current.srcObject = null;
        videoRef.current.src = url;
        videoRef.current.playbackRate = speed;
        videoRef.current.muted = true;
        videoRef.current.play().then(() => setProcessing(true));
    }
  };
  const toggleCamera = async () => {
      if (isLive) stopCamera();
      else {
          try {
              const stream = await navigator.mediaDevices.getUserMedia({ video: { width: 1280, height: 720 } });
              streamRef.current = stream;
              videoRef.current.src = "";
              videoRef.current.srcObject = stream;
              videoRef.current.play();
              setIsLive(true);
              setProcessing(true);
          } catch (e) { alert("Camera Access Denied"); }
      }
  };
  const stopCamera = () => {
      if (streamRef.current) streamRef.current.getTracks().forEach(t => t.stop());
      setIsLive(false);
      setProcessing(false);
  };
  const cycleSpeed = () => {
      const speeds = [1.0, 2.0, 4.0, 8.0];
      setSpeed(speeds[(speeds.indexOf(speed) + 1) % speeds.length]);
  };

  const chartData = [
    { name: 'PED', count: stats.cumulative.person, color: '#d946ef' },
    { name: '2W', count: stats.cumulative.two_wheeler, color: '#facc15' },
    { name: 'CAR', count: stats.cumulative.car, color: '#4ade80' },
    { name: 'HVY', count: stats.cumulative.heavy, color: '#f97316' },
  ];

  return (
    <div className="dashboard">
      <aside className="sidebar">
        <div className="logo-container">
            <Activity className="logo-icon" color="#3b82f6" />
            <span className="logo-text">TRAFFIC<span style={{color:'#fff'}}>GUARD</span>.AI</span>
        </div>

        <div className="menu-group">
            <div className="stat-header">CONTROLS</div>
            <button className="btn-pro" onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}>
                {theme === 'dark' ? <Sun size={18}/> : <Moon size={18}/>} Theme
            </button>
            
             <button className={`btn-pro ${isLive?'active':''}`} onClick={toggleCamera}>
                {isLive ? <StopCircle size={18}/> : <Video size={18}/>} Live Feed
            </button>

            {!isLive && (
                <button className="btn-pro" onClick={cycleSpeed}>
                    <Zap size={18}/> Speed: {speed}x
                </button>
            )}
        </div>

        <div className="menu-group">
            <div className="stat-header">ALERTS</div>
            <div className={`incident-box`}>
                {!stats.incidents.collision && !stats.incidents.fire && !stats.incidents.fight && 
                    <div style={{opacity:0.5, fontSize:'0.9rem'}}>No Active Threats</div>}
                
                {stats.incidents.collision && <div className="alert-row collision"><AlertTriangle size={18}/> COLLISION</div>}
                {stats.incidents.fire && <div className="alert-row fire"><Flame size={18}/> FIRE DETECTED</div>}
                {stats.incidents.fight && <div className="alert-row fight"><ShieldAlert size={18}/> FIGHTING</div>}
            </div>
        </div>
        
        <div style={{marginTop:'auto'}}>
            <div className="stat-header">DEVICE</div>
            <div className="btn-pro" style={{cursor:'default'}}>
                <div style={{width:8, height:8, background:'#10b981', borderRadius:'50%'}}></div>
                SYSTEM ONLINE
            </div>
        </div>
      </aside>

      <main className="main-feed">
        <div className="viewport">
          {image ? <img src={image} /> : <div className="placeholder">// SIGNAL LOST // STANDBY</div>}
        </div>
        
        <div className="controls">
            <div style={{display:'flex', alignItems:'center', gap:20, width:'100%'}}>
                <MapPin size={20} color="#64748b" />
                <div style={{flex:1}}>
                    <div style={{fontSize:'0.8rem', color:'#64748b'}}>LIVE LOCATION</div>
                    <div style={{fontWeight:600}}>Cyber City, Intersection 04</div>
                </div>
                
                <div style={{height:30, width:1, background:'rgba(255,255,255,0.1)'}}></div>
                
                <label className="btn-pro" style={{background:'var(--accent-primary)', color:'white', borderColor:'transparent'}}>
                    <Camera size={18} /> Upload Footage
                    <input type="file" onChange={handleUpload} accept="video/*" style={{display: 'none'}} />
                </label>
            </div>
        </div>
      </main>

      <aside className="stats-panel">
        <div>
            <div className="stat-header">TRAFFIC DENSITY</div>
            <div className="congestion-meter">
                <div className="score-display" style={{color: stats.congestion === 'HEAVY JAM' ? '#ef4444' : (stats.congestion === 'MODERATE' ? '#f59e0b' : '#10b981')}}>
                    {stats.score}
                </div>
                <div style={{fontSize:'0.9rem', fontWeight:600}}>{stats.congestion}</div>
            </div>
        </div>

        <div>
            <div className="stat-header">VEHICLE CLASSIFICATION</div>
            <div className="grid-stats">
                <div className="mini-card"><span>Pedestrians</span><strong>{stats.cumulative.person}</strong></div>
                <div className="mini-card"><span>2-Wheelers</span><strong>{stats.cumulative.two_wheeler}</strong></div>
                <div className="mini-card"><span>Cars</span><strong>{stats.cumulative.car}</strong></div>
                <div className="mini-card"><span>Heavy</span><strong>{stats.cumulative.heavy}</strong></div>
            </div>
        </div>

        <div style={{flex:1, minHeight:200}}>
             <div className="stat-header">REAL-TIME METRICS</div>
             <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData}>
              <XAxis dataKey="name" tick={{fontSize: 10, fill: '#64748b'}} axisLine={false} tickLine={false} />
              <Tooltip cursor={{fill: 'rgba(255,255,255,0.05)'}} contentStyle={{ background: '#18181b', border: '1px solid #333', borderRadius: '8px' }} />
              <Bar dataKey="count" radius={[4, 4, 0, 0]} barSize={30}>
                {chartData.map((e, i) => <Cell key={i} fill={e.color} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </aside>

      <video ref={videoRef} style={{ display: 'none' }} playsInline muted loop />
      <canvas ref={canvasRef} style={{ display: 'none' }} />
    </div>
  )
}

export default App
