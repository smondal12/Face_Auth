import { Link, useNavigate } from "react-router-dom";
import { useState, useEffect } from "react";
import "../styles/dashboard.css";

function Dashboard() {
  const navigate = useNavigate();

  const user = JSON.parse(
    localStorage.getItem("loggedInUser")
  );

  const [darkMode, setDarkMode] = useState(
    JSON.parse(localStorage.getItem("darkMode")) ?? true
  );

  useEffect(() => {
    if (!user) {
      navigate("/login");
    }
  }, [user, navigate]);

  if (!user) return null;

  const toggleTheme = () => {
    const newMode = !darkMode;

    setDarkMode(newMode);

    localStorage.setItem(
      "darkMode",
      JSON.stringify(newMode)
    );
  };

  const handleLogout = () => {
    localStorage.removeItem("loggedInUser");
    navigate("/");
  };

  const getGreeting = () => {
    const hour = new Date().getHours();

    if (hour < 12) return "Good Morning";
    if (hour < 18) return "Good Afternoon";

    return "Good Evening";
  };

  return (
    <div
      className={
        darkMode
          ? "dashboard dark-mode"
          : "dashboard light-mode"
      }
    >
      {/* SIDEBAR */}

      <aside className="sidebar">
        <div className="logo">
          <h2>🏦 FaceBank</h2>
        </div>
      <div className="sidebar-top">
        <ul className="menu">
          <li className="active">📊 Dashboard</li>

          <li>
            <Link to="/transaction">
              💸 Transactions
            </Link>
          </li>

          <li>📜 Transaction History</li>

          <li>💳 Card Activities</li>

          <li>👛 My Wallet</li>

          <li>🔔 Notifications</li>
        </ul>
      </div>
      <div className="sidebar-bottom">
        <div className="preferences">
          <h4>Preferences</h4>

          <div className="theme-row">
            <span>Dark Mode</span>

            <label className="switch">
              <input
                type="checkbox"
                checked={darkMode}
                onChange={toggleTheme}
              />
              <span className="slider"></span>
            </label>
          </div>

          <p>🔒 Privacy</p>

          <button
            className="logout-btn"
            onClick={handleLogout}
          >
            Logout
          </button>
        </div>

        <div className="profile-footer">
          <img
            src={
              user.faceImage ||
              "https://cdn-icons-png.flaticon.com/512/3135/3135715.png"
            }
            alt="profile"
          />
        </div>
          <div>
            <h5>{user.name}</h5>
            <small>{user.email}</small>
          </div>
        </div>
      </aside>

      {/* CENTER CONTENT */}

      <main className="main-content">
        <div className="top-header">
          <h1>
            {getGreeting()}, {user.name}
          </h1>

          <input
            type="text"
            placeholder="Search..."
            className="search-box"
          />
        </div>

        {/* SUMMARY */}

        <div className="summary-cards">
          <div className="card">
            <h3>Total Balance</h3>

            <h2>
              ₹
              {Number(
                user.balance || 245000
              ).toLocaleString()}
            </h2>
          </div>

          <div className="card">
            <h3>Total Spent</h3>

            <h2>₹45,000</h2>
          </div>

          <div className="card">
            <h3>Total Savings</h3>

            <h2>₹2,00,000</h2>
          </div>
        </div>

        {/* USER PANEL */}

        <div className="user-card">
          <img
            src={
              user.faceImage ||
              "https://cdn-icons-png.flaticon.com/512/3135/3135715.png"
            }
            alt="profile"
          />

          <div>
            <h2>{user.name}</h2>

            <p>
              Customer ID:
              {user.customerId}
            </p>

            <p>{user.email}</p>

            <p>{user.mobile}</p>

            <p>
              Account:
              {user.account}
            </p>
          </div>
        </div>

        {/* HISTORY */}

        <div className="history-card">
          <h2>Transaction History</h2>

          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Date</th>
                <th>Amount</th>
                <th>Status</th>
              </tr>
            </thead>

            <tbody>
              <tr>
                <td>Amazon</td>
                <td>01 Aug 2025</td>
                <td>₹2,000</td>
                <td className="success">
                  Success
                </td>
              </tr>

              <tr>
                <td>Electric Bill</td>
                <td>03 Aug 2025</td>
                <td>₹1,200</td>
                <td className="success">
                  Success
                </td>
              </tr>

              <tr>
                <td>Netflix</td>
                <td>06 Aug 2025</td>
                <td>₹499</td>
                <td className="success">
                  Success
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </main>

      {/* RIGHT PANEL */}

      <aside className="wallet-panel">
        <div className="wallet-card">
          <h2>My Wallet</h2>

          <h1>
            ₹
            {Number(
              user.balance || 245000
            ).toLocaleString()}
          </h1>

          <p>{user.account}</p>
        </div>

        <div className="notification-card">
          <h2>Notifications</h2>

          <ul>
            <li>✅ Login Successful</li>
            <li>🔐 Face Authentication Verified</li>
            <li>📨 OTP Sent Successfully</li>
            <li>🛡️ Security Check Passed</li>
          </ul>
        </div>
      </aside>
    </div>
  );
}

export default Dashboard;