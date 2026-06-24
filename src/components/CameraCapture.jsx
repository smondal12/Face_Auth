import { useRef, useState } from "react";
import Webcam from "react-webcam";

function CameraCapture() {

  const webcamRef = useRef(null);

  const [cameraOn, setCameraOn] =
    useState(false);

  const [captured, setCaptured] =
    useState("");

  const captureFace = () => {

    const imageSrc =
      webcamRef.current.getScreenshot();

    setCaptured(imageSrc);

    alert("Face Verified Successfully");
  };

  return (
    <div className="camera-card">

      <h2>🔐 Face Authentication</h2>

      <button
        className="camera-btn"
        onClick={() =>
          setCameraOn(!cameraOn)
        }
      >
        {cameraOn
          ? "Turn Camera OFF"
          : "Turn Camera ON"}
      </button>

      {cameraOn && (
        <>
          <Webcam
            ref={webcamRef}
            screenshotFormat="image/jpeg"
            className="webcam"
          />

          <button
            className="capture-btn"
            onClick={captureFace}
          >
            Verify Face
          </button>
        </>
      )}

      {captured && (
        <img
          src={captured}
          alt="captured"
          className="captured-img"
        />
      )}

    </div>
  );
}

export default CameraCapture;