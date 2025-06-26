export default function Input({ className = '', ...props }) {
  return (
    <input
      {...props}
      className={
        'rounded-lg border border-gray-300 px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 ' +
        className
      }
    />
  );
}