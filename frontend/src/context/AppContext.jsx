import { createContext, useContext, useState } from 'react';

const AppContext = createContext();

export const AppProvider = ({ children }) => {
    const [selectedArea, setSelectedArea] = useState(null);
    const [areas, setAreas] = useState([]);

    return (
        <AppContext.Provider value={{ selectedArea, setSelectedArea, areas, setAreas }}>
            {children}
        </AppContext.Provider>
    );
};

export const useAppContext = () => {
    const context = useContext(AppContext);
    if (!context) {
        throw new Error('useAppContext must be used within AppProvider');
    }
    return context;
};
