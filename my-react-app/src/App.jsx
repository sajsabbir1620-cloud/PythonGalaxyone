 import React, { useState } from 'react';

function App() {
  const [isRegistering, setIsRegistering] = useState(false);
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [phoneNumber, setPhoneNumber] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');

  const RENDER_BACKEND_URL = "https://pythongalaxyone.onrender.com";

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage("Connecting to server...");

    try {
      if (isRegistering) {
        const res = await fetch(`${RENDER_BACKEND_URL}/register`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            username,
            email,
            phone_number: phoneNumber,
            password
          })
        });
        const data = await res.json();

        if (res.ok) {
          setMessage("Account created successfully! You can now log in.");
          setIsRegistering(false);
        } else {
          setMessage(data.detail || "Registration failed.");
        }
      } else {
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);

        const res = await fetch(`${RENDER_BACKEND_URL}/api/v1/login`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
          body: formData
        });
        const data = await res.json();

        if (res.ok) {
          localStorage.setItem('token', data.access_token);
          setMessage("Logged in successfully!");
        } else {
          setMessage(data.detail || "Invalid credentials.");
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

      <form onSubmit={handleSubmit}>
        <div style={{ marginBottom: '10px' }}>
          <label style={{ display: 'block', fontSize: '14px' }}>Username:</label>
          <input
            type="text"
            style={{ width: '100%', padding: '8px', marginTop: '4px', boxSizing: 'border-box' }}
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
          />
        </div>

        {isRegistering && (
          <>
            <div style={{ marginBottom: '10px' }}>
              <label style={{ display: 'block', fontSize: '14px' }}>Email Address:</label>
              <input
                type="email"
                placeholder="name@example.com"
                style={{ width: '100%', padding: '8px', marginTop: '4px', boxSizing: 'border-box' }}
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>

            <div style={{ marginBottom: '10px' }}>
              <label style={{ display: 'block', fontSize: '14px' }}>Phone Number (Optional):</label>
              <input
                type="tel"
                placeholder="+1 123 456 7890"
                style={{ width: '100%', padding: '8px', marginTop: '4px', boxSizing: 'border-box' }}
                value={phoneNumber}
                onChange={(e) => setPhoneNumber(e.target.value)}
              />
            </div>
          </>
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
          {isRegistering ? 'Register Account' : 'Log In'}
        </button>
      </form>

      <div style={{ marginTop: '20px', textAlign: 'center' }}>
        <p style={{ fontSize: '14px' }}>
          {isRegistering ? 'Already have an account?' : "Don't have an account?"}
        </p>
        <button
          type="button"
          onClick={() => { setIsRegistering(!isRegistering); setMessage(''); }}
          style={{ background: 'none', border: 'none', color: '#0070f3', cursor: 'pointer', textDecoration: 'underline' }}
        >
          {isRegistering ? 'Switch to Login' : 'Create an Account'}
        </button>
      </div>
    </div>
  );
}

export default App;