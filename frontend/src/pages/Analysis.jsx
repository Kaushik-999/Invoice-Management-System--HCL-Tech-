import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";

function Analysis() {
  const [invoices, setInvoices] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/invoices")
      .then((res) => setInvoices(res.data.invoices))
      .catch(() => setError("Unable to load invoices"));
  }, []);

  return (
    <div>

      <h1 className="text-2xl font-bold mb-2">
        Invoice Analysis
      </h1>

      <p className="text-gray-500 mb-6">
        Select an invoice to perform validation.
      </p>

      {error && <p>{error}</p>}

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">

        {invoices.map((invoice) => (

          <div
            key={invoice._id}
            className="bg-white border border-gray-200 rounded-xl p-5"
          >

            <h2 className="font-semibold">
              {invoice.invoice_number}
            </h2>

            <p className="text-gray-500 mt-2">
              {invoice.vendor_name}
            </p>

            <p className="my-3">
              Status: {invoice.status.replace("_", " ")}
            </p>

            <Link
              to={`/invoices/${invoice._id}`}
              className="inline-block bg-blue-600 text-white px-4 py-2 rounded-lg"
            >
              Open Analysis
            </Link>

          </div>

        ))}

      </div>

    </div>
  );
}

export default Analysis;