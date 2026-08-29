const API_BASE_URL = 'https://pythongalaxyone.onrender.com/api/v1';

// 1. Send SMS Code before Register
export async function sendSmsCode(phoneNumber) {
  const response = await fetch(`${API_BASE_URL}/auth/send-sms?phone_number=${encodeURIComponent(phoneNumber)}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  });
  if (!response.ok) throw new Error('Failed to send SMS code');
  return await response.json();
}

// 2. Register New User
export async function registerUser(phoneNumber, password, role = "buyer", verificationCode = "123456", storeName = null) {
  const response = await fetch(`${API_BASE_URL}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      phone_number: phoneNumber,
      password: password,
      role: role,
      verification_code: verificationCode,
      store_name: storeName
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Registration failed');
  }

  return await response.json();
}

// 3. Login User
export async function loginUser(phoneNumber, password) {
  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      phone_number: phoneNumber,
      password: password
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Invalid phone number or password');
  }

  const data = await response.json();
  localStorage.setItem('access_token', data.access_token);
  return data;
}