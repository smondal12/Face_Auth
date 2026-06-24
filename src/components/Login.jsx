import API from "../services/api";

import { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import Webcam from "react-webcam";
import "../styles/auth.css";

function Login() {
  const navigate = useNavigate();
  const webcamRef = useRef(null);

  const [isRegister, setIsRegister] = useState(false);
  const [faceImage, setFaceImage] = useState("");

  // Camera State
  const [cameraOn, setCameraOn] = useState(false);

  const [formData, setFormData] = useState({
    name: "",
    customerId: "",
    mobile: "",
    email: "",
    account: "",
    password: "",
    remember: false,
  });

  // Turn Camera ON/OFF
  const toggleCamera = () => {
    setCameraOn(!cameraOn);
  };

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;

    setFormData({
      ...formData,
      [name]: type === "checkbox" ? checked : value,
    });
  };

  // Capture Face
  const captureFace = () => {
    if (!webcamRef.current) {
      alert("Camera is not active");
      return;
    }

    const imageSrc = webcamRef.current.getScreenshot();

    if (!imageSrc) {
      alert("Please allow camera access");
      return;
    }

    setFaceImage(imageSrc);
    alert("Face Captured Successfully");
  };

  // Register User
  const handleRegister = async () => {
  try {

    if (!faceImage) {
      alert("Please capture your face before registration.");
      return;
    }

    const passwordRegex =
      /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&]).{8,}$/;

    if (!passwordRegex.test(formData.password)) {
      alert(
        "Password must contain:\n" +
        "• At least 8 characters\n" +
        "• One uppercase letter\n" +
        "• One lowercase letter\n" +
        "• One number\n" +
        "• One special character"
      );
      return;
    }

    const response = await API.post("/auth/register", {
      name: formData.name,
      customerId: formData.customerId,
      mobile: formData.mobile,
      email: formData.email,
      account: formData.account,
      password: formData.password,
      faceImage: faceImage,
    });


    if (response.data.success) {
      alert("Registration Successful");

      setIsRegister(false);

      setFormData({
        name: "",
        customerId: "",
        mobile: "",
        email: "",
        account: "",
        password: "",
        remember: false,
      });

      setFaceImage("");
      setCameraOn(false);
    } else {
      alert(response.data.message);
    }
  } catch (error) {
  console.error("FULL ERROR:", error);

  if (error.response) {
    console.log(error.response.data);
    console.log(error.response.status);
  }

  alert(
    error.response?.data?.message ||
    error.message
  );
}
};


  // Login User
  const handleLogin = async () => {
  try {
    if (!faceImage) {
      alert("Please capture your face.");
      return;
    }

    const response = await API.post("/auth/login", {
      account: formData.account,
      password: formData.password,
      faceImage: faceImage,
    });

   if (response.data.success) {

  const userData = {
    customerId: response.data.customerId,
    account: formData.account,
    name: response.data.name || "User",
    email: response.data.email || "",
    mobile: response.data.mobile || "",
    balance: response.data.balance || 245000
  };

  localStorage.setItem(
    "loggedInUser",
    JSON.stringify(userData)
  );

  alert("Login Successful");

  navigate("/dashboard");
}

else 
    {
      alert(response.data.message);
    }
  } catch (error) {
  console.error(error);

  alert(
    error.response?.data?.message ||
    error.message ||
    "Login Failed"
  );
}
};
  const handleSubmit = (e) => {
    e.preventDefault();

    if (isRegister) {
      handleRegister();
    } else {
      handleLogin();
    }
  };

  return (
    <div className="auth-container">
      <form
        className="login-card"
        onSubmit={handleSubmit}
      >
        <h1 className="auth-title">
          {isRegister ? "Register User" : "Bank Login"}
        </h1>

        <p className="auth-subtitle">
          AI Banking Authentication System
        </p>

        {isRegister && (
          <>
            <input
              type="text"
              name="name"
              placeholder="Full Name"
              value={formData.name}
              onChange={handleChange}
              required
            />

            <input
              type="text"
              name="customerId"
              placeholder="Customer ID"
              value={formData.customerId}
              onChange={handleChange}
              required
            />

            <input
              type="text"
              name="mobile"
              placeholder="Mobile Number"
              value={formData.mobile}
              onChange={handleChange}
              required
            />

            <input
              type="email"
              name="email"
              placeholder="Email ID"
              value={formData.email}
              onChange={handleChange}
              required
            />
          </>
        )}

        <input
          type="text"
          name="account"
          placeholder="Account Number"
          value={formData.account}
          onChange={handleChange}
          required
        />

        <input
          type="password"
          name="password"
          placeholder="Password"
          value={formData.password}
          onChange={handleChange}
          required
        />

        {/* CAMERA SECTION */}

        <div className="camera-section">
          <button
            type="button"
            className="camera-toggle-btn"
            onClick={toggleCamera}
          >
            {cameraOn
              ? "📷 Turn Camera Off"
              : "📷 Turn Camera On"}
          </button>

          {cameraOn && (
            <>
              <Webcam
                audio={false}
                ref={webcamRef}
                screenshotFormat="image/jpeg"
                className="webcam"
              />

              <button
                type="button"
                className="capture-btn"
                onClick={captureFace}
              >
                Capture Face
              </button>
            </>
          )}

          {faceImage && (
            <div className="preview-section">
              <h4>Captured Face</h4>

              <img
                src={faceImage}
                alt="Captured Face"
                className="captured-face"
              />
            </div>
          )}
        </div>

        {/* OPTIONS */}

        <div className="auth-options">
          <label className="remember-me">
            <input
              type="checkbox"
              name="remember"
              checked={formData.remember}
              onChange={handleChange}
            />

            Remember Password
          </label>

          {!isRegister && (
            <span className="forgot-password">
              Forgot Password?
            </span>
          )}
        </div>

        <button
          type="submit"
          className="auth-btn"
        >
          {isRegister ? "Register" : "Login"}
        </button>

        <div className="switch-auth">
          {isRegister ? (
            <>
              Already have an account?{" "}
              <span
                className="switch-link"
                onClick={() => setIsRegister(false)}
              >
                Login
              </span>
            </>
          ) : (
            <>
              New User?{" "}
              <span
                className="switch-link"
                onClick={() => setIsRegister(true)}
              >
                Register Here
              </span>
            </>
          )}
        </div>
      </form>
    </div>
  );
}

export default Login;