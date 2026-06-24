import TransactionForm from "../components/TransactionForm";
import "../styles/transaction.css";

function TransactionPage() {
return ( <div className="transaction-page">


  <div className="transaction-header">
    <h1> Secure Money Transfer</h1>

    <p>
      Transfer money securely after successful login authentication.
    </p>
  </div>

  <div className="transaction-container">

    <div className="transaction-left">
      <TransactionForm />
    </div>

  </div>

</div>


);
}

export default TransactionPage;