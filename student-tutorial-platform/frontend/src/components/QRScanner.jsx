import React, { useState } from 'react';
import { QrReader } from 'react-qr-reader';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';

const QRScanner = () => {
  const [data, setData] = useState('No result');
  const navigate = useNavigate();

  const handleResult = (result, error) => {
    if (!!result) {
      setData(result?.text);
      // Assuming the QR code contains the session ID or some identifier
      // For now, we just navigate to the registration form
      navigate('/register', { state: { qrData: result?.text } });
    }

    if (!!error) {
      console.info(error);
    }
  };

  return (
    <motion.div 
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="scanner-container"
      style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '100vh', background: '#f0f2f5' }}
    >
      <h2 style={{ marginBottom: '20px', color: '#333' }}>Scan QR Code to Register</h2>
      <div style={{ width: '300px', height: '300px', border: '2px solid #333', borderRadius: '10px', overflow: 'hidden' }}>
        <QrReader
          onResult={handleResult}
          constraints={{ facingMode: 'environment' }}
          style={{ width: '100%' }}
        />
      </div>
      <p style={{ marginTop: '20px', color: '#666' }}>{data}</p>
    </motion.div>
  );
};

export default QRScanner;
