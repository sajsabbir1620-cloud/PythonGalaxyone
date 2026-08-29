 import React, { useState } from 'react';

function App() {
  const [isRegistering, setIsRegistering] = useState(false);
  const [regStep, setRegStep] = useState(1); // Step 1: Request SMS, Step 2: Complete Register

  const [phoneNumber, setPhoneNumber] = useState('');
  const [password, setPassword] = useState('');
  const [verificationCode, setVerificationCode] = useState('');
  const [role, setRole] = useState('buyer');
  const [message, setMessage] = useState('');

  const RENDER_BACKEND_URL = "https://pythongalaxyone.onrender.com/api/v1";

  // Step 1: Request SMS Code
  const handleSendSms = async (e) => {
    e.preventDefault();
    setMessage("Sending 6-digit verification code...");

    try {
      const res = await fetch(`${RENDER_BACKEND_URL}/auth/send-sms?phone_number=${encodeURIComponent(phoneNumber)}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
      const data = await res.json();

      if (res.ok) {
        setMessage(`Code sent! (Debug Code: ${data.code})`);
        setRegStep(2);
      } else {
        setMessage(data.detail || "Failed to send SMS code.");
      }
    } catch (err) {
      setMessage("Error connecting to backend server.");
    }
  };

  // Step 2: Complete Registration OR Handle Login
  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage("Connecting to server...");

    try {
      if (isRegistering) {
        // Complete Registration
        const res = await fetch(`${RENDER_BACKEND_URL}/auth/register`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            phone_number: phoneNumber,
            password: password,
            role: role,
            verification_code: verificationCode
          })
        });
        const data = await res.json();

        if (res.ok) {
          setMessage("Account created successfully! Please log in.");
          setIsRegistering(false);
          setRegStep(1);
        } else {
          setMessage(data.detail || "Registration failed.");
        }
      } else {
        // Handle Login
        const res = await fetch(`${RENDER_BACKEND_URL}/auth/login`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            phone_number: phoneNumber,
            password: password
          })
        });
        const data = await res.json();

        if (res.ok) {
          localStorage.setItem('access_token', data.access_token);
          setMessage("Logged in successfully!");
        } else {
          setMessage(data.detail || "Invalid phone number or password.");
        }
      }
    } catch (err) {
      setMessage("Error connecting to backend server.");
    }
  };

  return (
    <div style={{ maxWidth: '380px', margin: '40px auto', padding: '24px', border: '1px solid #ccc', borderRadius: '8px', fontFamily: 'sans-serif' }}>
      <h2>{isRegistering ? 'Create New Account' : 'Sign In'}</h2>

      {message && <p style={{ color: 'blue', fontSize: '14px' }}>{message}</p>}

      {isRegistering && regStep === 1 ? (
        /* STEP 1: PHONE NUMBER & ROLE FOR SMS */
        <form onSubmit={handleSendSms}>
          <div style={{ marginBottom: '10px' }}>
            <label style={{ display: 'block', fontSize: '14px' }}>Phone Number:</label>
            <input
              type="tel"
              placeholder="+11234567890"
              style={{ width: '100%', padding: '8px', marginTop: '4px', boxSizing: 'border-box' }}
              value={phoneNumber}
              onChange={(e) => setPhoneNumber(e.target.value)}
              required
            />
          </div>

          <div style={{ marginBottom: '15px' }}>
            <label style={{ display: 'block', fontSize: '14px' }}>Account Type:</label>
            <select
              style={{ width: '100%', padding: '8px', marginTop: '4px', boxSizing: 'border-box' }}
              value={role}
              onChange={(e) => setRole(e.target.value)}
            >
              <option value="buyer">Buyer</option>
              <option value="seller">Seller</option>
            </select>
          </div>

          <button type="submit" style={{ width: '100%', padding: '10px', backgroundColor: '#0070f3', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 'bold' }}>
            Send 6-Digit Code
          </button>
        </form>
      ) : (
        /* STEP 2: REGISTRATION DETAILS OR LOGIN FORM */
        <form onSubmit={handleSubmit}>
          <div style={{ marginBottom: '10px' }}>
            <label style={{ display: 'block', fontSize: '14px' }}>Phone Number:</label>
            <input
              type="tel"
              placeholder="+11234567890"
              style={{ width: '100%', padding: '8px', marginTop: '4px', boxSizing: 'border-box' }}
              value={phoneNumber}
              onChange={(e) => setPhoneNumber(e.target.value)}
              required
            />
          </div>

          {isRegistering && (
            <div style={{ marginBottom: '10px' }}>
              <label style={{ display: 'block', fontSize: '14px' }}>6-Digit Verification Code:</label>
              <input
                type="text"
                placeholder="123456"
                style={{ width: '100%', padding: '8px', marginTop: '4px', boxSizing: 'border-box' }}
                value={verificationCode}
                onChange={(e) => setVerificationCode(e.target.value)}
                required
              />
            </div>
          )}

          <div style={{ marginBottom: '15px' }}>
            <label style={{ display: 'block', fontSize: '14px' }}>Password:</label>
            <input
              type="password"
              style={{ width: '100%', padding: '8px', marginTop: '4px', boxSizing: 'border-box' }}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button type="submit" style={{ width: '100%', padding: '10px', backgroundColor: '#0070f3', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 'bold' }}>
            {isRegistering ? 'Complete Registration' : 'Log In'}
          </button>
        </form>
      )}

      <div style={{ marginTop: '20px', textAlign: 'center' }}>
        <p style={{ fontSize: '14px' }}>
          {isRegistering ? 'Already have an account?' : "Don't have an account?"}
        </p>
        <button
          type="button"
          onClick={() => {
            setIsRegistering(!isRegistering);
            setRegStep(1);
            setMessage('');
          }}
          style={{ background: 'none', border: 'none', color: '#0070f3', cursor: 'pointer', textDecoration: 'underline' }}
        >
          {isRegistering ? 'Switch to Login' : 'Create an Account'}
        </button>
      </div>
    </div>
  );
}

export default App;