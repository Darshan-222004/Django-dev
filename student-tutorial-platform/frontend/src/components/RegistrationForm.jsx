import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import axios from 'axios';
import toast, { Toaster } from 'react-hot-toast';

const RegistrationForm = () => {
    const navigate = useNavigate();

    // State to hold all form input values
    const [formData, setFormData] = useState({
        father_name: '',
        mother_name: '',
        email: '',
        phone_number: '',
        student_name: '',
        student_class: '',
        school_name: '',
        last_year_marks: '',
        address: '',
        city: '',
        state: '',
        pincode: '',
        preferred_subjects: 'MATH',
        occupation: '',
        alternate_phone: '',
        mode_of_payment: 'CASH',
        emi_plans: ''
    });

    // State for the spotlight effect (mouse position)
    const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 });

    // Effect to track mouse movement for the spotlight background
    useEffect(() => {
        const handleMouseMove = (e) => {
            setMousePosition({ x: e.clientX, y: e.clientY });
        };

        window.addEventListener('mousemove', handleMouseMove);
        return () => window.removeEventListener('mousemove', handleMouseMove);
    }, []);

    // Update state when user types in any input field
    const handleChange = (e) => {
        setFormData({ ...formData, [e.target.name]: e.target.value });
    };

    // Handle form submission
    const handleSubmit = async (e) => {
        e.preventDefault(); // Prevent default page reload
        const loadingToast = toast.loading('Registering...');
        try {
            // Send POST request to Django backend
            await axios.post('http://127.0.0.1:8000/api/parents/', formData);

            // Show success message and redirect
            toast.success('Registration Successful!', { id: loadingToast });
            navigate('/thanks');
        } catch (error) {
            console.error(error);
            // Handle errors (e.g., validation failure from backend)
            if (error.response && error.response.data) {
                // Show specific error messages from backend
                const errorData = error.response.data;
                const errorMessages = Object.values(errorData).flat().join('\n');
                toast.error(errorMessages || 'Registration Failed. Please check your inputs.', { id: loadingToast, duration: 5000 });
            } else {
                toast.error('Registration Failed. Please try again.', { id: loadingToast });
            }
        }
    };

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
                initial={{ y: 50, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ duration: 0.5 }}
                style={formContainerStyle}
            >
                <Toaster />
                <h2 style={{ textAlign: 'center', color: '#fff', marginBottom: '30px', fontSize: '2rem' }}>Parent Registration</h2>
                <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>

                    <div style={{ display: 'flex', gap: '10px' }}>
                        <input type="text" name="father_name" placeholder="Father's Name" onChange={handleChange} required style={inputStyle} />
                        <input type="text" name="mother_name" placeholder="Mother's Name" onChange={handleChange} required style={inputStyle} />
                    </div>

                    <input type="text" name="occupation" placeholder="Occupation" onChange={handleChange} style={inputStyle} />

                    <input type="email" name="email" placeholder="Email" onChange={handleChange} required style={inputStyle} />
                    <div style={{ display: 'flex', gap: '10px' }}>
                        <input type="tel" name="phone_number" placeholder="Phone Number" onChange={handleChange} required style={inputStyle} />
                        <input type="tel" name="alternate_phone" placeholder="Alternate Phone (Optional)" onChange={handleChange} style={inputStyle} />
                    </div>

                    <h3 style={sectionTitleStyle}>Student Details</h3>
                    <input type="text" name="student_name" placeholder="Student Name" onChange={handleChange} required style={inputStyle} />
                    <div style={{ display: 'flex', gap: '10px' }}>
                        <input type="text" name="student_class" placeholder="Class" onChange={handleChange} required style={inputStyle} />
                        <input type="text" name="school_name" placeholder="School Name" onChange={handleChange} required style={inputStyle} />
                    </div>
                    <input type="text" name="last_year_marks" placeholder="Last Year Marks/Grade" onChange={handleChange} required style={inputStyle} />

                    <h3 style={sectionTitleStyle}>Address</h3>
                    <textarea name="address" placeholder="Address" onChange={handleChange} required style={{ ...inputStyle, minHeight: '60px' }} />
                    <div style={{ display: 'flex', gap: '10px' }}>
                        <input type="text" name="city" placeholder="City" onChange={handleChange} required style={inputStyle} />
                        <input type="text" name="state" placeholder="State" onChange={handleChange} required style={inputStyle} />
                        <input type="text" name="pincode" placeholder="Pincode" onChange={handleChange} required style={inputStyle} />
                    </div>

                    <h3 style={sectionTitleStyle}>Course & Payment</h3>
                    <select name="preferred_subjects" onChange={handleChange} style={inputStyle} className="dark-dropdown">
                        <option value="MATH">Mathematics</option>
                        <option value="SCIENCE">Science</option>
                        <option value="ENGLISH">English</option>
                        <option value="HINDI">Hindi</option>
                        <option value="SOCIAL_STUDIES">Social Studies</option>
                        <option value="MULTIPLE">Multiple Subjects</option>
                    </select>

                    <div style={{ display: 'flex', gap: '10px' }}>
                        <select name="mode_of_payment" onChange={handleChange} style={inputStyle} className="dark-dropdown">
                            <option value="CASH">Cash</option>
                            <option value="ONLINE">Online</option>
                            <option value="CHEQUE">Cheque</option>
                            <option value="EMI">EMI</option>
                        </select>
                        {formData.mode_of_payment === 'EMI' && (
                            <input type="text" name="emi_plans" placeholder="EMI Plan Details" onChange={handleChange} style={inputStyle} />
                        )}
                    </div>

                    <motion.button
                        whileHover={{ scale: 1.02, boxShadow: "0px 0px 15px rgba(255, 255, 255, 0.2)" }}
                        whileTap={{ scale: 0.98 }}
                        type="submit"
                        style={buttonStyle}
                    >
                        Register
                    </motion.button>
                </form>
            </motion.div>
        </div>
    );
};

const containerStyle = {
    minHeight: '100vh',
    width: '100%',
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    background: '#000000',
    padding: '20px',
    position: 'relative',
    // overflow: 'hidden' // Removed to allow scrolling if form is tall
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

const formContainerStyle = {
    background: 'rgba(10, 10, 10, 0.8)',
    backdropFilter: 'blur(10px)',
    padding: '40px',
    borderRadius: '20px',
    boxShadow: '0 20px 50px rgba(0,0,0,0.5)',
    border: '1px solid rgba(255, 255, 255, 0.1)',
    maxWidth: '600px',
    width: '100%',
    position: 'relative',
    zIndex: 2
};

const sectionTitleStyle = {
    color: '#888',
    marginTop: '15px',
    borderBottom: '1px solid rgba(255,255,255,0.1)',
    paddingBottom: '5px',
    fontSize: '1rem',
    fontWeight: '400'
};

const inputStyle = {
    padding: '12px',
    borderRadius: '8px',
    border: '1px solid rgba(255, 255, 255, 0.1)',
    background: 'rgba(255, 255, 255, 0.05)',
    color: 'white',
    fontSize: '16px',
    width: '100%',
    boxSizing: 'border-box',
    outline: 'none',
    transition: 'border-color 0.3s ease'
};

const buttonStyle = {
    padding: '15px',
    backgroundColor: 'white',
    color: 'black',
    border: 'none',
    borderRadius: '8px',
    fontSize: '18px',
    cursor: 'pointer',
    marginTop: '20px',
    fontWeight: 'bold',
    width: '100%',
    transition: 'all 0.3s ease'
};

export default RegistrationForm;
