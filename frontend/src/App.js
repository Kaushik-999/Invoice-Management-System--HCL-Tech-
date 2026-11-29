import React from "react";

import {BrowserRouter,Routes,Route,Navigate} from "react-router-dom";

import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Invoices from "./pages/Invoices";
import InvoiceDetails from "./pages/InvoiceDetails";
import Analysis from "./pages/Analysis";
import Disputes from "./pages/Disputes";
import AuditLogs from "./pages/AuditLogs";

import Layout from "./components/Layout";

function ProtectedRoute({ children }){
  const user = localStorage.getItem("user");

  if (!user){
    return <Navigate to="/" replace />;
  }

  return children;
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Login />}/>
        <Route element={<ProtectedRoute><Layout/></ProtectedRoute>}>
          <Route path="/dashboard" element={<Dashboard/>}/>
          <Route path="/invoices" element={<Invoices/>}/>
          <Route path="/invoices/:id" element={<InvoiceDetails/>}/>
          <Route path="/analysis" element={<Analysis/>}/>
          <Route path="/disputes" element={<Disputes/>}/>
          <Route path="/audit-logs" element={<AuditLogs/>}/>
        </Route>
        <Route path="*" element={<Navigate to="/"/>}/>
      </Routes>
    </BrowserRouter>
  );
}

export default App;