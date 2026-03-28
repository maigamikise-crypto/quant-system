import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Layout from './components/layout/Layout'
import Dashboard from './pages/Dashboard'
import StockList from './pages/StockList'
import StockDetail from './pages/StockDetail'
import BacktestCenter from './pages/BacktestCenter'
import BacktestReport from './pages/BacktestReport'
import PortfolioBacktest from './pages/PortfolioBacktest'
import StrategyList from './pages/StrategyList'
import StrategyLeaderboard from './pages/StrategyLeaderboard'
import TradingCenter from './pages/TradingCenter'
import TradingSettings from './pages/TradingSettings'
import TaskCenter from './pages/TaskCenter'
import TaskDetail from './pages/TaskDetail'
import FactorResearch from './pages/FactorResearch'
import DataManagement from './pages/DataManagement'

function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/stocks" element={<StockList />} />
          <Route path="/stocks/:code" element={<StockDetail />} />
          <Route path="/backtest" element={<BacktestCenter />} />
          <Route path="/backtest/portfolio" element={<PortfolioBacktest />} />
          <Route path="/backtest/:id" element={<BacktestReport />} />
          <Route path="/strategies" element={<StrategyList />} />
          <Route path="/strategies/leaderboard" element={<StrategyLeaderboard />} />
          <Route path="/trading" element={<TradingCenter />} />
          <Route path="/trading/settings" element={<TradingSettings />} />
          <Route path="/tasks" element={<TaskCenter />} />
          <Route path="/tasks/:id" element={<TaskDetail />} />
          <Route path="/factors" element={<FactorResearch />} />
          <Route path="/data" element={<DataManagement />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}

export default App