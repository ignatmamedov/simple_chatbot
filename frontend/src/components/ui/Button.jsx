export default function Button({ children, className = '', ...props }) {
  return (
    <button
      {...props}
      className={
        'rounded-lg px-4 py-2 bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50 focus:outline-none ' +
        className
      }
    >
      {children}
    </button>
  );
}