import { useState, useCallback } from 'react';

export function useAppState() {
  const [isEmpty, setIsEmpty] = useState(true);
  const [hasSearched, setHasSearched] = useState(false);

  const transitionToResults = useCallback(() => {
    setHasSearched(true);
    setIsEmpty(false);
  }, []);

  const resetToEmpty = useCallback(() => {
    setIsEmpty(true);
    setHasSearched(false);
  }, []);

  return {
    isEmpty,
    hasSearched,
    transitionToResults,
    resetToEmpty
  };
}
