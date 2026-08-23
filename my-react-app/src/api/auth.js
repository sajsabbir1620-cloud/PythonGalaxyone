 const API_BASE_URL = 'https://pythongalaxyone.onrender.com/api/v1';

// 1. Obtain JWT Access Token from FastAPI (/token)
export async function loginUser(username, password) {
  const formData = new URLSearchParams();
  formData.append('username', username);
  formData.append('password', password);

  const response = await fetch(`${API_BASE_URL}/token`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: formData,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Invalid username or password');
  }

  const data = await response.json();
  localStorage.setItem('access_token', data.access_token);
  return data;
}

// 2. Register New User (Username, Password, Email, Phone)
export async function registerUser(username, password, email, phoneNumber) {
  const response = await fetch(`https://pythongalaxyone.onrender.com/register`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      username: username,
      password: password,
      email: email,
      phone_number: phoneNumber,
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Registration failed');
  }

  return await response.json();
}

// 3. Fetch Protected Data using Bearer Token
export async function fetchProtectedData(endpoint) {
  const token = localStorage.getItem('access_token');

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: 'GET',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
    },
  });

  if (!response.ok) {
    throw new Error('Failed to fetch protected resource');
  }

  return await response.json();
}