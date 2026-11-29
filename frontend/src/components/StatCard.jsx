import React from "react";

function StatCard({ title, value, icon, color }) {
  return (
    <div className="bg-white border border-gray-200
      rounded-xl p-3 sm:p-4 lg:p-5">

      <div className="flex items-center
        justify-between gap-2">

        <p className="text-xs sm:text-sm text-gray-500">
          {title}
        </p>

        <div className={`p-2 sm:p-3 rounded-lg ${color}`}>
          {icon}
        </div>

      </div>

      <h2 className="text-2xl sm:text-3xl
        font-bold mt-3">
        {value}
      </h2>

    </div>
  );
}

export default StatCard;