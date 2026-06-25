import React, { useEffect, useState, useRef } from 'react';
import ForceGraph3D from 'react-force-graph-3d';
import SpriteText from 'three-spritetext';
import Globe from 'react-globe.gl';

const API_URL = './incidents.json';

// Typewriter component for AI Analysis
const TypewriterText = ({ text }) => {
  const [displayedText, setDisplayedText] = useState('');
  const [currentIndex, setCurrentIndex] = useState(0);

  useEffect(() => {
    setDisplayedText('');
    setCurrentIndex(0);
  }, [text]);

  useEffect(() => {
    if (currentIndex < text.length) {
      const timeout = setTimeout(() => {
        setDisplayedText(prev => prev + text[currentIndex]);
        setCurrentIndex(prev => prev + 1);
      }, 30);
      return () => clearTimeout(timeout);
    }
  }, [currentIndex, text]);

  return (
    <span>
      {displayedText}
      <span className="blinking-cursor">█</span>
    </span>
  );
};

const Dashboard = ({ onLogout }) => {
  const [incidents, setIncidents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeIncident, setActiveIncident] = useState(null);
  const [viewMode, setViewMode] = useState('topology'); // 'topology' | 'globe'
  const audioCtxRef = useRef(null);

  // Hardcoded graph data for visualization
  const graphData = {
    nodes: [
      { id: "internet", type: "entry", val: 15 },
      { id: "EC2_Web_Server", type: "resource", val: 10 },
      { id: "WebServerRole", type: "iam", val: 8 },
      { id: "S3_Bucket_Public", type: "data", val: 8 },
      { id: "S3_Bucket_Private", type: "data", val: 8 },
      { id: "Lambda_DataProcessor", type: "resource", val: 10 },
      { id: "DataProcessorRole", type: "iam", val: 8 },
      { id: "AdminRole", type: "target", val: 20 }
    ],
    links: [
      { source: "internet", target: "EC2_Web_Server", name: "network_access", isAttack: true },
      { source: "EC2_Web_Server", target: "WebServerRole", name: "assumes_role", isAttack: true },
      { source: "WebServerRole", target: "S3_Bucket_Public", name: "s3:GetObject", isAttack: false },
      { source: "WebServerRole", target: "Lambda_DataProcessor", name: "lambda:Invoke", isAttack: true },
      { source: "Lambda_DataProcessor", target: "DataProcessorRole", name: "assumes_role", isAttack: true },
      { source: "DataProcessorRole", target: "S3_Bucket_Private", name: "s3:GetObject", isAttack: false },
      { source: "DataProcessorRole", target: "AdminRole", name: "sts:AssumeRole", isAttack: true }
    ]
  };

  const arcsData = [...Array(15).keys()].map(() => ({
    startLat: (Math.random() - 0.5) * 180,
    startLng: (Math.random() - 0.5) * 360,
    endLat: 38.9, // Washington DC
    endLng: -77.0,
    color: ['#ff003c', '#ffb703', '#ffffff'][Math.floor(Math.random() * 3)]
  }));

  const containerRef = useRef();
  const [dimensions, setDimensions] = useState({ width: 800, height: 600 });

  useEffect(() => {
    const fetchIncidents = async () => {
      try {
        const response = await fetch(API_URL);
        const data = await response.json();
        setIncidents(data.incidents || []);
      } catch (err) {
        console.error("Failed to fetch incidents", err);
      } finally {
        setLoading(false);
      }
    };
    
    fetchIncidents();
    const interval = setInterval(fetchIncidents, 10000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (!containerRef.current) return;
    const updateDimensions = () => {
      setDimensions({
        width: containerRef.current.clientWidth,
        height: containerRef.current.clientHeight || 500
      });
    };
    // Slight delay to ensure CSS has applied
    setTimeout(updateDimensions, 100);
    window.addEventListener('resize', updateDimensions);
    return () => window.removeEventListener('resize', updateDimensions);
  }, [viewMode]);

  const playSiren = () => {
    try {
      if (!audioCtxRef.current) {
        audioCtxRef.current = new (window.AudioContext || window.webkitAudioContext)();
      }
      const ctx = audioCtxRef.current;
      const osc = ctx.createOscillator();
      const gainNode = ctx.createGain();
      osc.type = 'sawtooth';
      
      // Siren sweep up and down
      osc.frequency.setValueAtTime(600, ctx.currentTime);
      osc.frequency.linearRampToValueAtTime(1200, ctx.currentTime + 0.3);
      osc.frequency.linearRampToValueAtTime(600, ctx.currentTime + 0.6);
      
      gainNode.gain.setValueAtTime(0, ctx.currentTime);
      gainNode.gain.linearRampToValueAtTime(0.1, ctx.currentTime + 0.1);
      gainNode.gain.linearRampToValueAtTime(0, ctx.currentTime + 0.6);
      
      osc.connect(gainNode);
      gainNode.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.6);
    } catch (e) {}
  };

  const handleIncidentClick = (inc) => {
    setActiveIncident(inc);
    playSiren();
  };

  const getTargetNode = (findingType) => {
    if (!findingType) return null;
    if (findingType.includes('S3')) return 'S3_Bucket_Public';
    if (findingType.includes('EC2')) return 'EC2_Web_Server';
    if (findingType.includes('IAM')) return 'AdminRole';
    return 'internet';
  };

  const getAnalysis = (findingType) => {
    if (!findingType) return "System Standby. Click an incident below for expert analysis.";
    if (findingType.includes('BitcoinTool')) return "[AI ANALYSIS] Cryptocurrency mining software detected on EC2. Indicates severe compromise. A Boto3 remediation script has been generated to isolate the instance via Security Group modifications.";
    if (findingType.includes('PortProbe')) return "[AI ANALYSIS] Unprotected port probe detected. Attackers are scanning for vulnerabilities. EC2 isolation protocols are recommended.";
    if (findingType.includes('BucketBlockPublicAccessDisabled')) return "[AI ANALYSIS] Critical S3 Policy Change: Public access block was disabled. Data exfiltration risk is HIGH. Auto-remediation has restored the public block settings.";
    return "[AI ANALYSIS] Threat detected. Generating auto-remediation response.";
  };

  const exportCSV = () => {
    if (incidents.length === 0) {
      alert("No incidents to export.");
      return;
    }
    const headers = "IncidentID,Timestamp,FindingType,ResourceID,Region\n";
    const csvContent = incidents.map(inc => {
      return `${inc.IncidentID?.S},${inc.Timestamp?.S},${inc.FindingType?.S},${inc.ResourceID?.S},${inc.Region?.S}`;
    }).join("\n");
    
    const blob = new Blob([headers + csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `AEGIS_SOC_Report_${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  return (
    <div className="dashboard-layout" style={{ paddingBottom: '50px' }}>
      <header className="header">
        <div className="header-left">
          <div className="glitch-wrapper">
            <h2 className="glitch" data-text="AEGIS Operations">AEGIS Operations</h2>
          </div>
        </div>
        <div style={{ display: 'flex', gap: '10px' }}>
          <button onClick={exportCSV} className="btn" style={{ background: 'transparent', border: '1px solid #00ffaa', color: '#00ffaa' }}>[ DOWNLOAD REPORT ]</button>
          <button onClick={onLogout} className="logout-btn">System Disconnect</button>
        </div>
      </header>

      {/* METRICS BAR */}
      <div className="metrics-bar">
        <div className="metric-card critical">
          <span className="metric-label">Threat Level</span>
          <span className="metric-value">CRITICAL</span>
        </div>
        <div className="metric-card warning">
          <span className="metric-label">System Health</span>
          <span className="metric-value">87%</span>
        </div>
        <div className="metric-card success">
          <span className="metric-label">Mitigated Attacks</span>
          <span className="metric-value">{incidents.length}</span>
        </div>
        <div className="metric-card">
          <span className="metric-label">Active Nodes</span>
          <span className="metric-value">8</span>
        </div>
      </div>

      <div className="grid">
        {/* Left Column: Graph or Globe */}
        <div className="glass-panel">
          <div className="panel-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <span className="panel-icon">#</span> 
              {viewMode === 'topology' ? 'ATTACK PATH TOPOLOGY (3D)' : 'GLOBAL THREAT MAP (3D)'}
            </div>
            <div style={{ display: 'flex', gap: '10px' }}>
              <button 
                onClick={() => setViewMode(v => v === 'topology' ? 'globe' : 'topology')}
                style={{
                  background: 'transparent',
                  border: '1px solid #ffb703',
                  color: '#ffb703',
                  padding: '2px 8px',
                  cursor: 'pointer',
                  fontFamily: 'monospace',
                  fontSize: '0.7rem'
                }}
              >
                [ TOGGLE VIEW ]
              </button>
            </div>
          </div>
          <div className="graph-container" ref={containerRef} style={{ width: '100%', height: '500px', overflow: 'hidden' }}>
            {viewMode === 'topology' ? (
              <ForceGraph3D
                width={dimensions.width}
                height={dimensions.height}
                graphData={graphData}
                nodeRelSize={6}
                nodeColor={(node) => {
                  const isHighlighted = activeIncident && getTargetNode(activeIncident.FindingType?.S) === node.id;
                  if (isHighlighted) return '#ffb703';
                  if (node.type === 'target') return '#ff003c';
                  if (node.type === 'entry') return '#888888';
                  return '#00f2fe';
                }}
                nodeThreeObjectExtend={true}
                nodeThreeObject={(node) => {
                  const sprite = new SpriteText(node.id);
                  sprite.color = '#ffffff';
                  sprite.textHeight = 4;
                  sprite.position.y = -10;
                  return sprite;
                }}
                linkColor={(link) => {
                  const highlightedNode = activeIncident ? getTargetNode(activeIncident.FindingType?.S) : null;
                  if (highlightedNode && (link.source.id === highlightedNode || link.target.id === highlightedNode)) {
                    return '#ffb703';
                  }
                  return link.isAttack ? '#ff003c' : '#333333';
                }}
                linkWidth={(link) => {
                  const highlightedNode = activeIncident ? getTargetNode(activeIncident.FindingType?.S) : null;
                  if (highlightedNode && (link.source.id === highlightedNode || link.target.id === highlightedNode)) return 4;
                  return link.isAttack ? 2 : 1;
                }}
                linkDirectionalArrowLength={5}
                linkDirectionalArrowRelPos={1}
                linkDirectionalParticles={(link) => link.isAttack ? 4 : 0}
                linkDirectionalParticleSpeed={0.01}
                linkDirectionalParticleColor={() => '#ff003c'}
                backgroundColor="#030303"
                dagMode="td"
                dagLevelDistance={60}
              />
            ) : (
              <Globe
                width={dimensions.width}
                height={dimensions.height}
                globeImageUrl="//unpkg.com/three-globe/example/img/earth-dark.jpg"
                bumpImageUrl="//unpkg.com/three-globe/example/img/earth-topology.png"
                backgroundColor="#030303"
                arcsData={arcsData}
                arcColor="color"
                arcDashLength={0.4}
                arcDashGap={0.2}
                arcDashAnimateTime={1500}
                arcsTransitionDuration={1000}
                arcStroke={0.5}
              />
            )}
          </div>
        </div>

        {/* Right Column: Incidents & Analysis */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          
          {/* Analysis Panel */}
          <div className="glass-panel">
            <div className="panel-header">
              <span className="panel-icon">{'>'}</span> SIMULATED AI ANALYSIS
            </div>
            <div style={{ padding: '1.5rem', color: activeIncident ? '#00ffaa' : '#888888', fontFamily: 'monospace', fontSize: '0.85rem', lineHeight: '1.5', minHeight: '120px' }}>
              <TypewriterText text={getAnalysis(activeIncident?.FindingType?.S)} />
            </div>
          </div>

          {/* Incidents Table */}
          <div className="glass-panel" style={{ flexGrow: 1, display: 'flex', flexDirection: 'column' }}>
            <div className="panel-header">
              <span className="panel-icon">_</span> INCIDENT LOG (Click to Analyze)
            </div>
            <div className="table-container" style={{ flexGrow: 1 }}>
              {loading ? (
                <p style={{ textAlign: 'center', padding: '3rem', color: '#888888', fontFamily: 'monospace' }}>Syncing data...</p>
              ) : incidents.length === 0 ? (
                <p style={{ textAlign: 'center', padding: '3rem', color: '#888888', fontFamily: 'monospace' }}>No incidents detected.</p>
              ) : (
                <table>
                  <thead>
                    <tr>
                      <th>Timestamp</th>
                      <th>Threat Signature</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {incidents.map((inc, i) => (
                      <tr 
                        key={i} 
                        onClick={() => handleIncidentClick(inc)}
                        style={{ 
                          cursor: 'pointer',
                          background: activeIncident === inc ? 'rgba(255, 183, 3, 0.1)' : 'transparent',
                          borderLeft: activeIncident === inc ? '3px solid #ffb703' : '3px solid transparent'
                        }}
                      >
                        <td className="time-cell">{inc.Timestamp?.S?.split('-')[1] || 'Unknown'}</td>
                        <td className="threat-cell" style={{ color: activeIncident === inc ? '#ffb703' : 'var(--danger)' }}>
                          {inc.FindingType?.S?.split('/')[1] || 'Unknown Threat'}
                        </td>
                        <td><span className="badge auto-remediated">Mitigated</span></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* TICKER MARQUEE */}
      <div className="ticker-wrap">
        <div className="ticker">
          <div className="ticker__item">GLOBAL INTEL: 45,021 malicious IPs blocked in last 24h</div>
          <div className="ticker__item alert">NEW ZERO-DAY EXPLOIT DETECTED IN WILD (CVE-2026-9991)</div>
          <div className="ticker__item">AWS US-EAST-1: Normal Operations</div>
          <div className="ticker__item">AEGIS AI ENGINE: Running in autonomous mitigation mode</div>
          <div className="ticker__item alert">BRUTE FORCE CAMPAIGN ORIGINATING FROM 192.168.x.x DETECTED</div>
        </div>
      </div>

    </div>
  );
};

export default Dashboard;
