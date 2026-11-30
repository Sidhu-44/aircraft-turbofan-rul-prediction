import React, { createContext, useContext, useState, useEffect } from 'react';

const DatasetContext = createContext();

export function DatasetProvider({ children }) {
  const [dataset, setDataset] = useState(() => {
    return localStorage.getItem('cmapss_dataset') || 'FD001';
  });

  const changeDataset = (newDataset) => {
    setDataset(newDataset);
    localStorage.setItem('cmapss_dataset', newDataset);
  };

  return (
    <DatasetContext.Provider value={{ dataset, setDataset: changeDataset }}>
      {children}
    </DatasetContext.Provider>
  );
}

export function useDataset() {
  const context = useContext(DatasetContext);
  if (!context) {
    throw new Error('useDataset must be used within a DatasetProvider');
  }
  return context;
}
