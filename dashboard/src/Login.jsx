import React, { useState, useEffect, useRef } from 'react';

const bootSequence = [
  "AEGIS KERNEL v9.0.1 INITIALIZING...",
  "LOADING CRYPTOGRAPHIC MODULES... [OK]",
  "ESTABLISHING SECURE CONNECTION TO AWS S3... [OK]",
  "BYPASSING LOCAL FIREWALL RULES... [OK]",
  "WARNING: UNAUTHORIZED ACCESS IS STRICTLY PROHIBITED.",
  "AWAITING OPERATOR CLEARANCE..."
];

const Login = ({ onLogin }) => {
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [bootText, setBootText] = useState([]);
  const [showInput, setShowInput] = useState(false);
  const [granted, setGranted] = useState(false);
  const audioCtxRef = useRef(null);

  useEffect(() => {
    // We only init AudioContext on user interaction to avoid browser policies
    // But since boot sequence is automatic, we might just use a silent start or skip audio until they click.
    let currentLine = 0;
    const interval = setInterval(() => {
      if (currentLine < bootSequence.length) {
        setBootText(prev => [...prev, bootSequence[currentLine]]);
        currentLine++;
      } else {
        clearInterval(interval);
        setTimeout(() => setShowInput(true), 500);
      }
    }, 400); // Speed of boot sequence
    
    return () => clearInterval(interval);
  }, []);

  const playBlip = () => {
    try {
      if (!audioCtxRef.current) {
        audioCtxRef.current = new (window.AudioContext || window.webkitAudioContext)();
      }
      const ctx = audioCtxRef.current;
      const osc = ctx.createOscillator();
      const gainNode = ctx.createGain();
      osc.type = 'square';
      osc.frequency.setValueAtTime(800, ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(400, ctx.currentTime + 0.05);
      gainNode.gain.setValueAtTime(0.05, ctx.currentTime);
      gainNode.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.05);
      osc.connect(gainNode);
      gainNode.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.05);
    } catch (e) {}
  };

  const speak = (text) => {
    if ('speechSynthesis' in window) {
      const msg = new SpeechSynthesisUtterance(text);
      msg.rate = 1.2;
      msg.pitch = 0.8;
      msg.volume = 1;
      window.speechSynthesis.speak(msg);
    }
  };

  const handleTyping = (e) => {
    setPassword(e.target.value);
    playBlip();
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (password === 'admin') {
      setGranted(true);
      speak("Access Granted. Initializing Security Operations Center.");
      setTimeout(() => onLogin(), 3000);
    } else {
      playBlip();
      setError('ACCESS_DENIED // invalid_credentials');
      setPassword('');
      setTimeout(() => setError(''), 2000);
    }
  };

  if (granted) {
    return (
      <div className="login-container" style={{ background: '#000' }}>
        <div style={{ color: '#00ffaa', fontFamily: 'monospace', fontSize: '2rem', textShadow: '0 0 10px #00ffaa' }}>
          ACCESS GRANTED. INITIALIZING SOC...
        </div>
      </div>
    );
  }

  return (
    <div className="login-container">
      <div className="terminal-box" style={{ 
        width: '600px', 
        background: 'rgba(0, 5, 0, 0.8)', 
        border: '1px solid #00ffaa',
        padding: '2rem',
        fontFamily: 'monospace',
        color: '#00ffaa',
        boxShadow: '0 0 20px rgba(0, 255, 170, 0.2)'
      }}>
        
        <div style={{ marginBottom: '2rem' }}>
          <div className="glitch-wrapper">
            <h1 className="glitch" data-text="AEGIS_SECURE_LOGIN" style={{ color: '#fff', textShadow: '0 0 10px #00ffaa', margin: 0 }}>AEGIS_SECURE_LOGIN</h1>
          </div>
        </div>

        <div className="boot-sequence" style={{ textAlign: 'left', marginBottom: '2rem', fontSize: '0.9rem', lineHeight: '1.5' }}>
          {bootText.map((line, i) => (
            <div key={i}>{'>'} {line}</div>
          ))}
          {!showInput && <div><span className="blinking-cursor">█</span></div>}
        </div>
        
        {showInput && (
          <form onSubmit={handleSubmit} style={{ textAlign: 'left' }}>
            <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '10px' }}>
              <span>{'>'} root@aegis:~# ./login.sh --key </span>
              <input 
                type="password" 
                value={password}
                onChange={handleTyping}
                autoFocus
                style={{
                  background: 'transparent',
                  border: 'none',
                  borderBottom: '1px solid #00ffaa',
                  color: '#00ffaa',
                  fontFamily: 'monospace',
                  fontSize: '1rem',
                  outline: 'none',
                  width: '150px'
                }}
              />
              <button type="submit" style={{
                background: 'rgba(0, 255, 170, 0.2)',
                border: '1px solid #00ffaa',
                color: '#00ffaa',
                padding: '5px 15px',
                cursor: 'pointer',
                fontFamily: 'monospace'
              }}>[ ENTER ]</button>
            </div>
            {error && <div style={{ color: '#ff003c', marginTop: '1rem', textShadow: '0 0 5px #ff003c' }}>[!] {error}</div>}
          </form>
        )}
      </div>
    </div>
  );
};

export default Login;
