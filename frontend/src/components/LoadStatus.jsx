import React, { useEffect, useState } from 'react';

const SLOW_AFTER_MS = 5000;

export default function LoadStatus({ status, onRetry }) {
  const [slow, setSlow] = useState(false);

  useEffect(() => {
    setSlow(false);
    if (status !== 'loading') return undefined;
    const timer = setTimeout(() => setSlow(true), SLOW_AFTER_MS);
    return () => clearTimeout(timer);
  }, [status]);

  if (status === 'failed') {
    return (
      <div className="load-status" role="alert">
        <span>Could not load market data.</span>
        <button className="primary" onClick={onRetry}>Try again</button>
      </div>
    );
  }

  if (status === 'loading' && slow) {
    return (
      <div className="load-status" role="status">
        The server is waking up. The first load can take a minute or two.
      </div>
    );
  }

  return null;
}
