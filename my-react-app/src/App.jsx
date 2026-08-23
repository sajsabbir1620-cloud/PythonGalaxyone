 import React, { useState } from 'react';

function AuthPage() {
  const [isRegistering, setIsRegistering] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');

  // Replace this with your exact live Render backend URL
  const RENDER_BACKEND_URL = "https://pythongalaxyone.onrender.com";

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage("Connecting to server...");

    try {
      if (isRegistering) {
        // Registration Request
        const res = await fetch(`${RENDER_BACKEND_URL}/register`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ username, password })
        });
        const data = await res.json();

        if (res.ok) {
          setMessage("Account created successfully! You can now log in.");
          setIsRegistering(false);
        } else {
          setMessage(data.detail || "Registration failed.");
        }
      } else {
        // Login Request (using FastAPI OAuth2 form data standard)
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);

        const res = await fetch(`${RENDER_BACKEND_URL}/token`, {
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
    <div style={{ maxWidth: '350px', margin: '50px auto', padding: '20px', border: '1px solid #ccc', borderRadius: '8px' }}>
      <h2>{isRegistering ? 'Create New Account' : 'Sign In'}</h2>

      {message && <p style={{ color: 'blue', fontSize: '14px' }}>{message}</p>}

      <form onSubmit={handleSubmit}>
        <div style={{ marginBottom: '10px' }}>
          <label>Username:</label>
          <input
            type="text"
            style={{ width: '100%', padding: '8px', marginTop: '4px' }}
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
          />
        </div>

        <div style={{ marginBottom: '15px' }}>
          <label>Password:</label>
          <input
            type="password"
            style={{ width: '100%', padding: '8px', marginTop: '4px' }}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </div>

        <button type="submit" style={{ width: '100%', padding: '10px', backgroundColor: '#0070f3', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>
          {isRegistering ? 'Register Account' : 'Log In'}
        </button>
      </form>

      <div style={{ marginTop: '20px', textAlign: 'center' }}>
        <p style={{ fontSize: '14px' }}>
          {isRegistering ? 'Already have an account?' : "Don't have an account?"}
        </p>
        <button
          onClick={() => { setIsRegistering(!isRegistering); setMessage(''); }}
          style={{ background: 'none', border: 'none', color: '#0070f3', cursor: 'pointer', textDecoration: 'underline' }}
        >
          {isRegistering ? 'Switch to Login' : 'Create an Account'}
        </button>
      </div>
    </div>
  );
}

export default AuthPage;