import React, { useEffect, useState } from "react";
import api from "../services/api";

function AuditLogs() {
  const [logs, setLogs] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/audit-logs")
      .then((res) => setLogs(res.data))
      .catch(() => setError("Unable to load audit logs"));
  }, []);

  return (
    <div>

      <h1 className="text-2xl font-bold">
        Audit Logs
      </h1>

      <p className="text-gray-500 mb-6">
        View invoice processing history.
      </p>

      {error && <p>{error}</p>}

      <div className="bg-white border border-gray-200 rounded-xl overflow-x-auto">

        <table className="w-full text-left text-sm">

          <thead className="bg-slate-100">

            <tr>
              <th className="p-4">Date and Time</th>
              <th className="p-4">Invoice Number</th>
              <th className="p-4">Action</th>
              <th className="p-4">Performed By</th>
            </tr>

          </thead>

          <tbody>

            {logs.map((log) => (

              <tr key={log._id} className="border-t border-gray-200">

                <td className="p-4">
                  {new Date(log.timestamp).toLocaleString()}
                </td>

                <td className="p-4">
                  {log.invoice_number}
                </td>

                <td className="p-4">
                  {log.action.replace("_", " ")}
                  {log.details && (
                    <span className="block text-gray-500 text-xs">
                      {log.details}
                    </span>
                  )}
                </td>

                <td className="p-4">
                  {log.user}
                </td>

              </tr>

            ))}

          </tbody>

        </table>

        {logs.length === 0 && !error && (
          <p className="p-5 text-gray-500">
            No audit logs available.
          </p>
        )}

      </div>

    </div>
  );
}

export default AuditLogs;