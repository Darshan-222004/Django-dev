import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';

const ThanksPage = () => {
    const navigate = useNavigate();
    const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 });

    useEffect(() => {
        const handleMouseMove = (e) => {
            setMousePosition({ x: e.clientX, y: e.clientY });
        };

        window.addEventListener('mousemove', handleMouseMove);
        return () => window.removeEventListener('mousemove', handleMouseMove);
    }, []);

    return (
        <div style={containerStyle}>
            {/* Spotlight Effect */}
            <div
                style={{
                    ...spotlightStyle,
                    background: `radial-gradient(600px circle at ${mousePosition.x}px ${mousePosition.y}px, rgba(255,255,255,0.06), transparent 40%)`
                }}
            />

            <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.8 }}
                style={contentStyle}
            >
                <div style={glowEffect}></div>
                <h1 style={titleStyle}>Thank You!</h1>
                <p style={subtitleStyle}>Your registration has been successfully submitted.</p>
                <p style={{ color: '#aaa', marginBottom: '40px' }}>We will contact you shortly.</p>

                <motion.button
                    whileHover={{ scale: 1.05, boxShadow: "0px 0px 15px rgba(255, 255, 255, 0.3)" }}
                    whileTap={{ scale: 0.95 }}
                    onClick={() => navigate('/')}
                    style={buttonStyle}
                >
                    Back to Home
                </motion.button>
            </motion.div>
        </div>
    );
};

const containerStyle = {
    height: '100vh',
    width: '100%',
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    background: '#000000',
    color: 'white',
    textAlign: 'center',
    position: 'relative',
    overflow: 'hidden'
};

const spotlightStyle = {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    pointerEvents: 'none',
    zIndex: 1
};

const contentStyle = {
    background: 'rgba(10, 10, 10, 0.8)',
    padding: '60px',
    borderRadius: '30px',
    border: '1px solid rgba(255, 255, 255, 0.1)',
    maxWidth: '600px',
    width: '90%',
    position: 'relative',
    zIndex: 2,
    boxShadow: '0 20px 50px rgba(0,0,0,0.5)'
};

const glowEffect = {
    position: 'absolute',
    top: '-50%',
    left: '50%',
    transform: 'translateX(-50%)',
    width: '200px',
    height: '200px',
    background: 'rgba(76, 175, 80, 0.2)', // Greenish glow for success
    filter: 'blur(80px)',
    borderRadius: '50%',
    pointerEvents: 'none'
};

const titleStyle = {
    fontSize: '3.5rem',
    marginBottom: '20px',
    fontWeight: '700',
    letterSpacing: '-1px',
    background: 'linear-gradient(to bottom, #fff, #999)',
    WebkitBackgroundClip: 'text',
    WebkitTextFillColor: 'transparent'
};

const subtitleStyle = {
    fontSize: '1.5rem',
    marginBottom: '10px',
    color: '#fff',
    fontWeight: '500'
};

const buttonStyle = {
    padding: '15px 40px',
    fontSize: '1.1rem',
    borderRadius: '50px',
    border: '1px solid rgba(255,255,255,0.2)',
    background: 'white',
    color: 'black',
    fontWeight: '600',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    textTransform: 'uppercase',
    letterSpacing: '1px'
};

export default ThanksPage;
