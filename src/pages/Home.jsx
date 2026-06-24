import Login from "../components/Login";
import "../styles/auth.css";
import bgimage from "../assets/bank.jpeg"

function Home() {
  return (
    <div className="home-container"
      style={{
        backgroundImage: `url(${bgimage})`,
      }}
    >
      <div className="overlay">
        <div className="left-section">
          <h1>AI Banking Security</h1>
          <p>
            Secure banking using Face Recognition & Liveness Detection
          </p>
        </div>

        <div className="right-section">
          <Login />
        </div>
      </div>
    </div>
  );
}

export default Home;