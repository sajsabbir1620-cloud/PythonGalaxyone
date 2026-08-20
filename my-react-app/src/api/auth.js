 const API_BASE_URL = ' https://pythongalaxyone.onrender.com/api/v1';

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
  // Store JWT token in browser localStorage
  localStorage.setItem('access_token', data.access_token);
  return data;
}

// 2. Fetch Protected Data using Bearer Token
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