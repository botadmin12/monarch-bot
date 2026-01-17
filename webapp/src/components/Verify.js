// webapp/src/components/Verify.js
import React, { useState, useRef, useEffect } from 'react';
import './Verify.css';

const Verify = () => {
  const [position, setPosition] = useState(0);
  const [isVerified, setIsVerified] = useState(false);
  const sliderRef = useRef(null);
  const isDragging = useRef(false);

  // Access Telegram WebApp Object
  const tg = window.Telegram?.WebApp;

  useEffect(() => {
    // Expand to full height on load
    if (tg) {
      tg.expand();
      tg.MainButton.hide(); // We don't need the main button
    }
  }, [tg]);

  const handleStart = (e) => {
    if (isVerified) return;
    isDragging.current = true;
  };

  const handleMove = (e) => {
    if (!isDragging.current || isVerified || !sliderRef.current) return;

    // Get X coordinate (mouse or touch)
    const clientX = e.touches ? e.touches[0].clientX : e.clientX;
    const rect = sliderRef.current.getBoundingClientRect();
    
    // Calculate new position
    let newPos = clientX - rect.left - 30; // 30 is half handle width
    const maxPos = rect.width - 60; // width minus handle width

    // Constrain logic
    if (newPos < 0) newPos = 0;
    if (newPos > maxPos) newPos = maxPos;

    setPosition(newPos);

    // Check for success (95% of the way)
    if (newPos >= maxPos * 0.95) {
      completeVerification();
    }
  };

  const handleEnd = () => {
    if (!isVerified) {
      isDragging.current = false;
      setPosition(0); // Snap back if not finished
    }
  };

  const completeVerification = () => {
    setIsVerified(true);
    isDragging.current = false;
    setPosition(sliderRef.current.clientWidth - 60); // Lock at end

    // Send Data to Telegram Bot
    if (tg) {
      // Haptic feedback for realism
      if (tg.HapticFeedback) tg.HapticFeedback.notificationOccurred('success');
      
      // Send the data the bot is waiting for
      tg.sendData(JSON.stringify({ verified: true }));
    }
  };

  return (
    <div className="terminal-container">
      <h2>Security Check</h2>
      
      <div className="status-log">
        <p>> IP: DETECTED</p>
        <p>> BOT_CHECK: <span style={{color: isVerified ? '#00ff41' : 'red'}}>
            {isVerified ? 'PASSED' : 'PENDING'}
          </span>
        </p>
      </div>
      <br />

      <div 
        className={`slider-container ${isVerified ? 'success-anim' : ''}`}
        ref={sliderRef}
        onMouseMove={handleMove}
        onTouchMove={handleMove}
        onMouseUp={handleEnd}
        onTouchEnd={handleEnd}
        onMouseLeave={handleEnd}
      >
        <div className="slider-text">
          {isVerified ? "ACCESS GRANTED" : "SLIDE TO VERIFY >>>"}
        </div>
        
        <div 
          className="slider-handle"
          style={{ left: `${position}px` }}
          onMouseDown={handleStart}
          onTouchStart={handleStart}
        >
          {isVerified ? "✔" : "➜"}
        </div>
      </div>
    </div>
  );
};

export default Verify;