import { useState } from "react";

function TransactionForm() {

  const [receiver, setReceiver] = useState("");
  const [amount, setAmount] = useState("");
  const [otp, setOtp] = useState("");

  const [generatedOtp, setGeneratedOtp] =
    useState("");

  const [otpVerified, setOtpVerified] =
    useState(false);

  const sendOtp = () => {

    const randomOtp = Math.floor(
      100000 + Math.random() * 900000
    ).toString();

    setGeneratedOtp(randomOtp);

    alert(
      `OTP Sent Successfully\n\nOTP: ${randomOtp}`
    );
  };

  const verifyOtp = () => {

    if (otp === generatedOtp) {
      setOtpVerified(true);
      alert("OTP Verified Successfully");
    } else {
      alert("Invalid OTP");
    }
  };

  const submitTransaction = () => {

    if (!otpVerified) {
      alert("Verify OTP First");
      return;
    }

    alert(
      `₹${amount} transferred successfully to ${receiver}`
    );
  };

  return (
    <div className="transfer-card">

      <h2>Money Transfer</h2>

      <input
        type="text"
        placeholder="Receiver Account Number"
        value={receiver}
        onChange={(e) =>
          setReceiver(e.target.value)
        }
      />

      <input
        type="number"
        placeholder="Amount"
        value={amount}
        onChange={(e) =>
          setAmount(e.target.value)
        }
      />

      <button
        className="otp-btn"
        onClick={sendOtp}
      >
        Generate OTP
      </button>

      <input
        type="text"
        placeholder="Enter OTP"
        value={otp}
        onChange={(e) =>
          setOtp(e.target.value)
        }
      />

      <button
        className="verify-btn"
        onClick={verifyOtp}
      >
        Verify OTP
      </button>

      <button
        className="transfer-btn"
        onClick={submitTransaction}
      >
        Submit Transaction
      </button>

    </div>
  );
}

export default TransactionForm;