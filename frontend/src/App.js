import React, { createContext, useContext, useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import axios from 'axios';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Auth Context
const AuthContext = createContext();

const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      fetchUser();
    } else {
      setLoading(false);
    }
  }, [token]);

  const fetchUser = async () => {
    try {
      const response = await axios.get(`${API}/me`);
      setUser(response.data);
    } catch (error) {
      localStorage.removeItem('token');
      setToken(null);
      delete axios.defaults.headers.common['Authorization'];
    } finally {
      setLoading(false);
    }
  };

  const login = async (username, password) => {
    try {
      const response = await axios.post(`${API}/login`, { username, password });
      const { access_token } = response.data;
      localStorage.setItem('token', access_token);
      setToken(access_token);
      axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;
      
      // Fetch user data to trigger state update
      const userResponse = await axios.get(`${API}/me`);
      setUser(userResponse.data);
      
      return true;
    } catch (error) {
      throw error;
    }
  };

  const register = async (username, email, password) => {
    try {
      const response = await axios.post(`${API}/register`, { username, email, password });
      const { access_token } = response.data;
      localStorage.setItem('token', access_token);
      setToken(access_token);
      axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;
      
      // Fetch user data to trigger state update
      const userResponse = await axios.get(`${API}/me`);
      setUser(userResponse.data);
      
      return true;
    } catch (error) {
      throw error;
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
    delete axios.defaults.headers.common['Authorization'];
  };

  return (
    <AuthContext.Provider value={{ user, login, register, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

// Particle Background Component
const ParticleBackground = () => {
  useEffect(() => {
    const canvas = document.getElementById('particles');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;

    const particles = [];
    const particleCount = 50;

    class Particle {
      constructor() {
        this.x = Math.random() * canvas.width;
        this.y = Math.random() * canvas.height;
        this.vx = (Math.random() - 0.5) * 0.5;
        this.vy = (Math.random() - 0.5) * 0.5;
        this.size = Math.random() * 2 + 1;
        this.opacity = Math.random() * 0.5 + 0.2;
      }

      update() {
        this.x += this.vx;
        this.y += this.vy;

        if (this.x < 0 || this.x > canvas.width) this.vx *= -1;
        if (this.y < 0 || this.y > canvas.height) this.vy *= -1;
      }

      draw() {
        ctx.globalAlpha = this.opacity;
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
        ctx.fillStyle = '#00D4FF';
        ctx.fill();
      }
    }

    for (let i = 0; i < particleCount; i++) {
      particles.push(new Particle());
    }

    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      particles.forEach(particle => {
        particle.update();
        particle.draw();
      });
      requestAnimationFrame(animate);
    };

    animate();

    const handleResize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  return <canvas id="particles" className="fixed inset-0 pointer-events-none z-0" />;
};

// Login Component
const Login = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const { login, register } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      if (isLogin) {
        await login(username, password);
      } else {
        await register(username, email, password);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <ParticleBackground />
      <div className="auth-form glass-card">
        <div className="auth-header">
          <h1 className="cyber-title">NEXUS</h1>
          <p className="auth-subtitle">Digital Command Center</p>
        </div>
        
        <div className="auth-toggle">
          <button 
            className={`toggle-btn ${isLogin ? 'active' : ''}`}
            onClick={() => setIsLogin(true)}
          >
            LOGIN
          </button>
          <button 
            className={`toggle-btn ${!isLogin ? 'active' : ''}`}
            onClick={() => setIsLogin(false)}
          >
            REGISTER
          </button>
        </div>

        <form onSubmit={handleSubmit} className="auth-form-content">
          <div className="input-group">
            <input
              type="text"
              placeholder="USERNAME"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="cyber-input"
              required
            />
          </div>
          
          {!isLogin && (
            <div className="input-group">
              <input
                type="email"
                placeholder="EMAIL"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="cyber-input"
                required
              />
            </div>
          )}
          
          <div className="input-group">
            <input
              type="password"
              placeholder="PASSWORD"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="cyber-input"
              required
            />
          </div>

          {error && <div className="error-message">{error}</div>}

          <button type="submit" className="cyber-button primary" disabled={loading}>
            {loading ? (
              <div className="loading-spinner"></div>
            ) : (
              isLogin ? 'ACCESS SYSTEM' : 'CREATE ACCOUNT'
            )}
          </button>
        </form>
      </div>
    </div>
  );
};

// Sidebar Navigation
const Sidebar = ({ activeTab, setActiveTab }) => {
  const { logout, user } = useAuth();

  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: '⚡' },
    { id: 'accounts', label: 'Accounts', icon: '🔐' },
    { id: 'emails', label: 'Email Addresses', icon: '📧' },
    { id: 'trials', label: 'Free Trials', icon: '🎯' },
    { id: 'security', label: 'Security Center', icon: '🛡️' },
  ];

  return (
    <div className="sidebar glass-card">
      <div className="sidebar-header">
        <h2 className="sidebar-title">NEXUS</h2>
        <div className="user-info">
          <div className="user-avatar">{user?.username?.[0]?.toUpperCase()}</div>
          <span className="username">{user?.username}</span>
        </div>
      </div>

      <nav className="sidebar-nav">
        {navItems.map(item => (
          <button
            key={item.id}
            className={`nav-item ${activeTab === item.id ? 'active' : ''}`}
            onClick={() => setActiveTab(item.id)}
          >
            <span className="nav-icon">{item.icon}</span>
            <span className="nav-label">{item.label}</span>
          </button>
        ))}
      </nav>

      <button className="logout-btn cyber-button secondary" onClick={logout}>
        <span>🚪</span> LOGOUT
      </button>
    </div>
  );
};

// Dashboard Component
const Dashboard = () => {
  const [stats, setStats] = useState({
    total_accounts: 0,
    monthly_spend: 0,
    active_trials: 0,
    security_score: 0
  });

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API}/dashboard/stats`);
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  return (
    <div className="dashboard">
      <h1 className="page-title">Command Center</h1>
      
      <div className="stats-grid">
        <div className="stat-card glass-card">
          <div className="stat-icon">🔐</div>
          <div className="stat-content">
            <div className="stat-number animated-number">{stats.total_accounts}</div>
            <div className="stat-label">Total Accounts</div>
          </div>
        </div>

        <div className="stat-card glass-card">
          <div className="stat-icon">💰</div>
          <div className="stat-content">
            <div className="stat-number animated-number">${stats.monthly_spend.toFixed(2)}</div>
            <div className="stat-label">Monthly Spend</div>
          </div>
        </div>

        <div className="stat-card glass-card">
          <div className="stat-icon">🎯</div>
          <div className="stat-content">
            <div className="stat-number animated-number">{stats.active_trials}</div>
            <div className="stat-label">Active Trials</div>
          </div>
        </div>

        <div className="stat-card glass-card">
          <div className="stat-icon">🛡️</div>
          <div className="stat-content">
            <div className="stat-number animated-number">{stats.security_score}%</div>
            <div className="stat-label">Security Score</div>
          </div>
        </div>
      </div>

      <div className="dashboard-content">
        <div className="welcome-section glass-card">
          <h2>Welcome to NEXUS</h2>
          <p>Your digital command center is ready. Manage your accounts, track trials, and secure your digital life.</p>
          <div className="quick-actions">
            <button className="cyber-button primary">Add Account</button>
            <button className="cyber-button secondary">Start Trial</button>
          </div>
        </div>
      </div>
    </div>
  );
};

// Accounts Component
const Accounts = () => {
  const [accounts, setAccounts] = useState([]);
  const [showAddForm, setShowAddForm] = useState(false);
  const [editingAccount, setEditingAccount] = useState(null);

  useEffect(() => {
    fetchAccounts();
  }, []);

  const fetchAccounts = async () => {
    try {
      const response = await axios.get(`${API}/accounts`);
      setAccounts(response.data);
    } catch (error) {
      console.error('Error fetching accounts:', error);
    }
  };

  const deleteAccount = async (id) => {
    if (window.confirm('Are you sure you want to delete this account?')) {
      try {
        await axios.delete(`${API}/accounts/${id}`);
        fetchAccounts();
      } catch (error) {
        console.error('Error deleting account:', error);
      }
    }
  };

  return (
    <div className="accounts">
      <div className="page-header">
        <h1 className="page-title">Account Vault</h1>
        <button 
          className="cyber-button primary"
          onClick={() => setShowAddForm(true)}
        >
          + Add Account
        </button>
      </div>

      <div className="accounts-grid">
        {accounts.map(account => (
          <div key={account.id} className="account-card glass-card">
            <div className="account-header">
              <h3 className="account-name">{account.platform_name}</h3>
              <div className={`account-status ${account.account_status.toLowerCase()}`}>
                {account.account_status}
              </div>
            </div>
            
            <div className="account-details">
              <div className="account-detail">
                <span className="detail-label">Username:</span>
                <span className="detail-value">{account.username}</span>
              </div>
              <div className="account-detail">
                <span className="detail-label">Email:</span>
                <span className="detail-value">{account.email_used}</span>
              </div>
              <div className="account-detail">
                <span className="detail-label">Category:</span>
                <span className="detail-value">{account.platform_category}</span>
              </div>
              {account.monthly_cost > 0 && (
                <div className="account-detail">
                  <span className="detail-label">Monthly Cost:</span>
                  <span className="detail-value cost">${account.monthly_cost}</span>
                </div>
              )}
            </div>

            <div className="account-actions">
              <button 
                className="cyber-button secondary small"
                onClick={() => setEditingAccount(account)}
              >
                Edit
              </button>
              <button 
                className="cyber-button danger small"
                onClick={() => deleteAccount(account.id)}
              >
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>

      {showAddForm && (
        <AccountForm 
          onClose={() => setShowAddForm(false)}
          onSuccess={() => {
            setShowAddForm(false);
            fetchAccounts();
          }}
        />
      )}

      {editingAccount && (
        <AccountForm 
          account={editingAccount}
          onClose={() => setEditingAccount(null)}
          onSuccess={() => {
            setEditingAccount(null);
            fetchAccounts();
          }}
        />
      )}
    </div>
  );
};

// Account Form Component
const AccountForm = ({ account, onClose, onSuccess }) => {
  const [formData, setFormData] = useState({
    platform_name: account?.platform_name || '',
    platform_url: account?.platform_url || '',
    username: account?.username || '',
    email_used: account?.email_used || '',
    password: account?.password || '',
    platform_category: account?.platform_category || 'OTHER',
    subscription_type: account?.subscription_type || 'FREE',
    monthly_cost: account?.monthly_cost || 0,
    annual_cost: account?.annual_cost || 0,
    two_fa_enabled: account?.two_fa_enabled || false,
    auto_renewal: account?.auto_renewal || false,
    notes: account?.notes || ''
  });

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (account) {
        await axios.put(`${API}/accounts/${account.id}`, formData);
      } else {
        await axios.post(`${API}/accounts`, formData);
      }
      onSuccess();
    } catch (error) {
      console.error('Error saving account:', error);
    }
  };

  return (
    <div className="modal-overlay">
      <div className="modal glass-card">
        <div className="modal-header">
          <h2>{account ? 'Edit Account' : 'Add New Account'}</h2>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>

        <form onSubmit={handleSubmit} className="account-form">
          <div className="form-row">
            <div className="input-group">
              <label>Platform Name *</label>
              <input
                type="text"
                name="platform_name"
                value={formData.platform_name}
                onChange={handleChange}
                className="cyber-input"
                required
              />
            </div>
            <div className="input-group">
              <label>Platform URL</label>
              <input
                type="url"
                name="platform_url"
                value={formData.platform_url}
                onChange={handleChange}
                className="cyber-input"
              />
            </div>
          </div>

          <div className="form-row">
            <div className="input-group">
              <label>Username *</label>
              <input
                type="text"
                name="username"
                value={formData.username}
                onChange={handleChange}
                className="cyber-input"
                required
              />
            </div>
            <div className="input-group">
              <label>Email Used *</label>
              <input
                type="email"
                name="email_used"
                value={formData.email_used}
                onChange={handleChange}
                className="cyber-input"
                required
              />
            </div>
          </div>

          <div className="form-row">
            <div className="input-group">
              <label>Password *</label>
              <input
                type="password"
                name="password"
                value={formData.password}
                onChange={handleChange}
                className="cyber-input"
                required
              />
            </div>
            <div className="input-group">
              <label>Category</label>
              <select
                name="platform_category"
                value={formData.platform_category}
                onChange={handleChange}
                className="cyber-select"
              >
                <option value="ENTERTAINMENT">Entertainment</option>
                <option value="PRODUCTIVITY">Productivity</option>
                <option value="SOCIAL">Social</option>
                <option value="FINANCE">Finance</option>
                <option value="SHOPPING">Shopping</option>
                <option value="GAMING">Gaming</option>
                <option value="UTILITIES">Utilities</option>
                <option value="OTHER">Other</option>
              </select>
            </div>
          </div>

          <div className="form-row">
            <div className="input-group">
              <label>Subscription Type</label>
              <select
                name="subscription_type"
                value={formData.subscription_type}
                onChange={handleChange}
                className="cyber-select"
              >
                <option value="FREE">Free</option>
                <option value="TRIAL">Trial</option>
                <option value="PAID">Paid</option>
              </select>
            </div>
            <div className="input-group">
              <label>Monthly Cost ($)</label>
              <input
                type="number"
                step="0.01"
                name="monthly_cost"
                value={formData.monthly_cost}
                onChange={handleChange}
                className="cyber-input"
              />
            </div>
          </div>

          <div className="checkbox-group">
            <label className="checkbox-label">
              <input
                type="checkbox"
                name="two_fa_enabled"
                checked={formData.two_fa_enabled}
                onChange={handleChange}
                className="cyber-checkbox"
              />
              <span className="checkmark"></span>
              Two-Factor Authentication Enabled
            </label>
            <label className="checkbox-label">
              <input
                type="checkbox"
                name="auto_renewal"
                checked={formData.auto_renewal}
                onChange={handleChange}
                className="cyber-checkbox"
              />
              <span className="checkmark"></span>
              Auto-Renewal Enabled
            </label>
          </div>

          <div className="input-group">
            <label>Notes</label>
            <textarea
              name="notes"
              value={formData.notes}
              onChange={handleChange}
              className="cyber-textarea"
              rows="3"
            />
          </div>

          <div className="form-actions">
            <button type="button" className="cyber-button secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="cyber-button primary">
              {account ? 'Update Account' : 'Create Account'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

// Emails Component
const Emails = () => {
  const [emails, setEmails] = useState([]);
  const [showAddForm, setShowAddForm] = useState(false);

  useEffect(() => {
    fetchEmails();
  }, []);

  const fetchEmails = async () => {
    try {
      const response = await axios.get(`${API}/emails`);
      setEmails(response.data);
    } catch (error) {
      console.error('Error fetching emails:', error);
    }
  };

  const deleteEmail = async (id) => {
    if (window.confirm('Are you sure you want to delete this email?')) {
      try {
        await axios.delete(`${API}/emails/${id}`);
        fetchEmails();
      } catch (error) {
        console.error('Error deleting email:', error);
      }
    }
  };

  return (
    <div className="emails">
      <div className="page-header">
        <h1 className="page-title">Email Management</h1>
        <button 
          className="cyber-button primary"
          onClick={() => setShowAddForm(true)}
        >
          + Add Email
        </button>
      </div>

      <div className="emails-list">
        {emails.map(email => (
          <div key={email.id} className="email-card glass-card">
            <div className="email-header">
              <div className="email-address">{email.email_address}</div>
              <div className={`email-purpose ${email.purpose.toLowerCase()}`}>
                {email.purpose}
              </div>
            </div>
            
            <div className="email-details">
              <div className="email-detail">
                <span className="detail-label">Provider:</span>
                <span className="detail-value">{email.provider}</span>
              </div>
              <div className="email-detail">
                <span className="detail-label">Security Status:</span>
                <span className={`detail-value security-${email.security_status.toLowerCase()}`}>
                  {email.security_status}
                </span>
              </div>
              {email.is_primary && (
                <div className="primary-badge">PRIMARY</div>
              )}
            </div>

            <div className="email-actions">
              <button 
                className="cyber-button danger small"
                onClick={() => deleteEmail(email.id)}
              >
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>

      {showAddForm && (
        <EmailForm 
          onClose={() => setShowAddForm(false)}
          onSuccess={() => {
            setShowAddForm(false);
            fetchEmails();
          }}
        />
      )}
    </div>
  );
};

// Email Form Component
const EmailForm = ({ onClose, onSuccess }) => {
  const [formData, setFormData] = useState({
    email_address: '',
    provider: '',
    purpose: 'PERSONAL',
    is_primary: false,
    associated_phone: '',
    security_status: 'UNKNOWN',
    notes: ''
  });

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${API}/emails`, formData);
      onSuccess();
    } catch (error) {
      console.error('Error saving email:', error);
    }
  };

  return (
    <div className="modal-overlay">
      <div className="modal glass-card">
        <div className="modal-header">
          <h2>Add New Email</h2>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>

        <form onSubmit={handleSubmit} className="email-form">
          <div className="form-row">
            <div className="input-group">
              <label>Email Address *</label>
              <input
                type="email"
                name="email_address"
                value={formData.email_address}
                onChange={handleChange}
                className="cyber-input"
                required
              />
            </div>
            <div className="input-group">
              <label>Provider *</label>
              <input
                type="text"
                name="provider"
                value={formData.provider}
                onChange={handleChange}
                className="cyber-input"
                placeholder="Gmail, Yahoo, Outlook, etc."
                required
              />
            </div>
          </div>

          <div className="form-row">
            <div className="input-group">
              <label>Purpose</label>
              <select
                name="purpose"
                value={formData.purpose}
                onChange={handleChange}
                className="cyber-select"
              >
                <option value="PERSONAL">Personal</option>
                <option value="WORK">Work</option>
                <option value="TRIALS">Trials</option>
                <option value="SHOPPING">Shopping</option>
                <option value="THROWAWAY">Throwaway</option>
              </select>
            </div>
            <div className="input-group">
              <label>Security Status</label>
              <select
                name="security_status"
                value={formData.security_status}
                onChange={handleChange}
                className="cyber-select"
              >
                <option value="SECURE">Secure</option>
                <option value="COMPROMISED">Compromised</option>
                <option value="UNKNOWN">Unknown</option>
              </select>
            </div>
          </div>

          <div className="input-group">
            <label>Associated Phone</label>
            <input
              type="tel"
              name="associated_phone"
              value={formData.associated_phone}
              onChange={handleChange}
              className="cyber-input"
            />
          </div>

          <div className="checkbox-group">
            <label className="checkbox-label">
              <input
                type="checkbox"
                name="is_primary"
                checked={formData.is_primary}
                onChange={handleChange}
                className="cyber-checkbox"
              />
              <span className="checkmark"></span>
              Primary Email
            </label>
          </div>

          <div className="input-group">
            <label>Notes</label>
            <textarea
              name="notes"
              value={formData.notes}
              onChange={handleChange}
              className="cyber-textarea"
              rows="3"
            />
          </div>

          <div className="form-actions">
            <button type="button" className="cyber-button secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="cyber-button primary">
              Add Email
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

// Trials Component
const Trials = () => {
  const [trials, setTrials] = useState([]);
  const [showAddForm, setShowAddForm] = useState(false);

  useEffect(() => {
    fetchTrials();
  }, []);

  const fetchTrials = async () => {
    try {
      const response = await axios.get(`${API}/trials`);
      setTrials(response.data);
    } catch (error) {
      console.error('Error fetching trials:', error);
    }
  };

  const deleteTrial = async (id) => {
    if (window.confirm('Are you sure you want to delete this trial?')) {
      try {
        await axios.delete(`${API}/trials/${id}`);
        fetchTrials();
      } catch (error) {
        console.error('Error deleting trial:', error);
      }
    }
  };

  return (
    <div className="trials">
      <div className="page-header">
        <h1 className="page-title">Trial Tracker</h1>
        <button 
          className="cyber-button primary"
          onClick={() => setShowAddForm(true)}
        >
          + Add Trial
        </button>
      </div>

      <div className="trials-grid">
        {trials.map(trial => (
          <div key={trial.id} className="trial-card glass-card">
            <div className="trial-header">
              <h3 className="trial-name">{trial.trial_type}</h3>
              <div className={`trial-status ${trial.is_cancelled ? 'cancelled' : 'active'}`}>
                {trial.is_cancelled ? 'Cancelled' : 'Active'}
              </div>
            </div>
            
            <div className="trial-details">
              <div className="trial-detail">
                <span className="detail-label">Platform:</span>
                <span className="detail-value">{trial.platform}</span>
              </div>
              <div className="trial-detail">
                <span className="detail-label">Start Date:</span>
                <span className="detail-value">
                  {new Date(trial.start_date).toLocaleDateString()}
                </span>
              </div>
              <div className="trial-detail">
                <span className="detail-label">End Date:</span>
                <span className="detail-value">
                  {new Date(trial.end_date).toLocaleDateString()}
                </span>
              </div>
              <div className="trial-detail">
                <span className="detail-label">Price After:</span>
                <span className="detail-value cost">${trial.price_after_trial}</span>
              </div>
            </div>

            <div className="trial-actions">
              <button 
                className="cyber-button danger small"
                onClick={() => deleteTrial(trial.id)}
              >
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>

      {showAddForm && (
        <TrialForm 
          onClose={() => setShowAddForm(false)}
          onSuccess={() => {
            setShowAddForm(false);
            fetchTrials();
          }}
        />
      )}
    </div>
  );
};

// Trial Form Component
const TrialForm = ({ onClose, onSuccess }) => {
  const [formData, setFormData] = useState({
    platform: '',
    email_used: '',
    trial_type: '',
    start_date: new Date().toISOString().split('T')[0],
    end_date: '',
    trial_length_days: 7,
    price_after_trial: 0,
    card_last_four: '',
    is_cancelled: false,
    cooldown_period_days: 0
  });

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const submitData = {
        ...formData,
        start_date: new Date(formData.start_date).toISOString(),
        end_date: new Date(formData.end_date).toISOString()
      };
      await axios.post(`${API}/trials`, submitData);
      onSuccess();
    } catch (error) {
      console.error('Error saving trial:', error);
    }
  };

  return (
    <div className="modal-overlay">
      <div className="modal glass-card">
        <div className="modal-header">
          <h2>Add New Trial</h2>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>

        <form onSubmit={handleSubmit} className="trial-form">
          <div className="form-row">
            <div className="input-group">
              <label>Platform *</label>
              <input
                type="text"
                name="platform"
                value={formData.platform}
                onChange={handleChange}
                className="cyber-input"
                required
              />
            </div>
            <div className="input-group">
              <label>Email Used *</label>
              <input
                type="email"
                name="email_used"
                value={formData.email_used}
                onChange={handleChange}
                className="cyber-input"
                required
              />
            </div>
          </div>

          <div className="input-group">
            <label>Trial Type *</label>
            <input
              type="text"
              name="trial_type"
              value={formData.trial_type}
              onChange={handleChange}
              className="cyber-input"
              placeholder="Free Trial, Premium Trial, etc."
              required
            />
          </div>

          <div className="form-row">
            <div className="input-group">
              <label>Start Date *</label>
              <input
                type="date"
                name="start_date"
                value={formData.start_date}
                onChange={handleChange}
                className="cyber-input"
                required
              />
            </div>
            <div className="input-group">
              <label>End Date *</label>
              <input
                type="date"
                name="end_date"
                value={formData.end_date}
                onChange={handleChange}
                className="cyber-input"
                required
              />
            </div>
          </div>

          <div className="form-row">
            <div className="input-group">
              <label>Trial Length (Days)</label>
              <input
                type="number"
                name="trial_length_days"
                value={formData.trial_length_days}
                onChange={handleChange}
                className="cyber-input"
              />
            </div>
            <div className="input-group">
              <label>Price After Trial ($)</label>
              <input
                type="number"
                step="0.01"
                name="price_after_trial"
                value={formData.price_after_trial}
                onChange={handleChange}
                className="cyber-input"
              />
            </div>
          </div>

          <div className="input-group">
            <label>Card Last Four Digits</label>
            <input
              type="text"
              name="card_last_four"
              value={formData.card_last_four}
              onChange={handleChange}
              className="cyber-input"
              maxLength="4"
              placeholder="1234"
            />
          </div>

          <div className="checkbox-group">
            <label className="checkbox-label">
              <input
                type="checkbox"
                name="is_cancelled"
                checked={formData.is_cancelled}
                onChange={handleChange}
                className="cyber-checkbox"
              />
              <span className="checkmark"></span>
              Trial Cancelled
            </label>
          </div>

          <div className="form-actions">
            <button type="button" className="cyber-button secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="cyber-button primary">
              Add Trial
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

// Security Center Component
const SecurityCenter = () => {
  return (
    <div className="security">
      <h1 className="page-title">Security Center</h1>
      
      <div className="security-overview glass-card">
        <h2>Security Overview</h2>
        <p>Monitor and improve your digital security posture.</p>
        
        <div className="security-metrics">
          <div className="metric">
            <div className="metric-label">Accounts with 2FA</div>
            <div className="metric-value">0%</div>
          </div>
          <div className="metric">
            <div className="metric-label">Weak Passwords</div>
            <div className="metric-value">0</div>
          </div>
          <div className="metric">
            <div className="metric-label">Compromised Emails</div>
            <div className="metric-value">0</div>
          </div>
        </div>
      </div>

      <div className="security-recommendations glass-card">
        <h3>Security Recommendations</h3>
        <ul>
          <li>Enable two-factor authentication on all important accounts</li>
          <li>Use unique, strong passwords for each account</li>
          <li>Regularly review and update your security settings</li>
          <li>Monitor your accounts for suspicious activity</li>
        </ul>
      </div>
    </div>
  );
};

// Main App Component
const MainApp = () => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const { user } = useAuth();

  const renderContent = () => {
    switch (activeTab) {
      case 'dashboard':
        return <Dashboard />;
      case 'accounts':
        return <Accounts />;
      case 'emails':
        return <Emails />;
      case 'trials':
        return <Trials />;
      case 'security':
        return <SecurityCenter />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <div className="main-app">
      <ParticleBackground />
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />
      <main className="main-content">
        {renderContent()}
      </main>
    </div>
  );
};

// Protected Route Component
const ProtectedRoute = ({ children }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="loading-screen">
        <div className="loading-spinner large"></div>
        <p>Initializing NEXUS...</p>
      </div>
    );
  }

  return user ? children : <Navigate to="/login" replace />;
};

// App Component
function App() {
  return (
    <AuthProvider>
      <div className="App">
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route 
              path="/*" 
              element={
                <ProtectedRoute>
                  <MainApp />
                </ProtectedRoute>
              } 
            />
          </Routes>
        </BrowserRouter>
      </div>
    </AuthProvider>
  );
}

export default App;