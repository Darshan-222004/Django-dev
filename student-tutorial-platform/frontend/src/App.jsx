import React, { useState, useEffect } from 'react';
import { Routes, Route, useLocation } from 'react-router-dom';
import QRScanner from './components/QRScanner';
import RegistrationForm from './components/RegistrationForm';
import WelcomePage from './components/WelcomePage';
import LoadingScreen from './components/LoadingScreen';
import ThanksPage from './components/ThanksPage';
import './App.css';

function App() {
  const [loading, setLoading] = useState(true);
  const location = useLocation();

  useEffect(() => {
    const timer = setTimeout(() => {
      setLoading(false);
    }, 3000);
    return () => clearTimeout(timer);
  }, []);

  if (loading) {
    return <LoadingScreen />;
  }

  return (
    <Routes>
      <Route path="/" element={<WelcomePage />} />
      <Route path="/scan" element={<QRScanner />} />
      <Route path="/register" element={<RegistrationForm />} />
      <Route path="/thanks" element={<ThanksPage />} />
    </Routes>
  );
}

export default App;
