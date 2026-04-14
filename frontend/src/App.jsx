import { useEffect, useMemo, useState } from 'react';
import axios from 'axios';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
  LineChart,
  Line,
  CartesianGrid,
  Legend
} from 'recharts';

const API_BASE = 'http://localhost:5000';

const formatPercentage = (value) => {
  if (value === undefined || value === null || Number.isNaN(value)) return 'N/A';
  const numeric = Number(value);
  const pct = numeric < 1 ? numeric * 100 : numeric;
  return `${pct.toFixed(1)}%`;
};

const formatStat = (value, decimals = 1) => {
  if (value === undefined || value === null || Number.isNaN(value)) return 'N/A';
  return Number(value).toFixed(decimals);
};

const keyStats = [
  { key: 'PTS', label: 'Points', type: 'stat' },
  { key: 'AST', label: 'Assists', type: 'stat' },
  { key: 'TRB', label: 'Rebounds', type: 'stat' },
  { key: 'FG%', label: 'FG %', type: 'pct' },
  { key: '3P%', label: '3P %', type: 'pct' },
  { key: 'FT%', label: 'FT %', type: 'pct' }
];

const advancedStats = [
  { key: 'eFG%', label: 'eFG %' },
  { key: 'TS%', label: 'TS %' },
  { key: 'PER', label: 'PER' },
  { key: 'USG%', label: 'Usage %' }
];

const createTrendData = (base) =>
  Array.from({ length: 10 }, (_, idx) => ({
    name: `G${idx + 1}`,
    pts: Number((base + idx * 0.25 + Math.sin(idx / 2) * 1.4).toFixed(1)),
    trend: Number((base + idx * 0.2).toFixed(1))
  }));

const App = () => {
  const [players, setPlayers] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(false);
  const [comparisonPlayers, setComparisonPlayers] = useState([]);
  const [leadersLimit, setLeadersLimit] = useState(10);
  const [leaderSort, setLeaderSort] = useState({ key: 'PTS', direction: 'desc' });
  const [filters, setFilters] = useState({
    position: 'All',
    team: 'All',
    minPoints: 0,
    minGames: 0,
    minAge: 18,
    maxAge: 40
  });
  const [searchTerm, setSearchTerm] = useState('');
  const [comparisonSearch, setComparisonSearch] = useState('');
  const [predictionInputs, setPredictionInputs] = useState({
    FG: '',
    REB: '',
    AST: '',
    MP: '',
    USG: ''
  });
  const [predictionResult, setPredictionResult] = useState(null);
  const [predictionResponse, setPredictionResponse] = useState(null);
  const [vegasLine, setVegasLine] = useState('');
  const [opponentRank, setOpponentRank] = useState('');
  const [restDays, setRestDays] = useState(1);
  const [models, setModels] = useState(['best']);
  const [selectedModel, setSelectedModel] = useState('best');
  const [predictionTeam, setPredictionTeam] = useState('All');

  useEffect(() => {
    const fetchPlayers = async () => {
      setLoading(true);
      try {
        const resp = await axios.get(`${API_BASE}/players`, { timeout: 5000 });
        setPlayers(resp.data.players || []);
        if (resp.data.players?.length) {
          setSelected(resp.data.players[0]);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchPlayers();
  }, []);

  useEffect(() => {
    const fetchModels = async () => {
      try {
        const resp = await axios.get(`${API_BASE}/models`, { timeout: 5000 });
        const available = resp.data.available_models || ['best'];
        setModels(available);
        setSelectedModel((prev) => (available.includes(prev) ? prev : available[0]));
      } catch (err) {
        console.error('Failed to load model list', err);
      }
    };
    fetchModels();
  }, []);

  const heroStats = useMemo(() => {
    if (!selected) return [];
    return keyStats.map((stat) => {
      const value = stat.type === 'pct' ? formatPercentage(selected[stat.key]) : formatStat(selected[stat.key]);
      return { ...stat, value };
    });
  }, [selected]);

  const shootingSplits = useMemo(() => {
    if (!selected) return [];
    return advancedStats.map((stat) => ({
      label: stat.label,
      value:
        stat.key.includes('%') || stat.label.includes('%')
          ? formatPercentage(selected[stat.key])
          : formatStat(selected[stat.key], 2)
    }));
  }, [selected]);

  const filteredPlayers = useMemo(
    () =>
      players.filter((player) => {
        const term = searchTerm.toLowerCase();
        const matchesTerm =
          player.Player.toLowerCase().includes(term) ||
          player.Tm?.toLowerCase().includes(term) ||
          player.Pos?.toLowerCase().includes(term);
        const matchesPosition = filters.position === 'All' || player.Pos === filters.position;
        const matchesTeam = filters.team === 'All' || player.Tm === filters.team;
        const matchesPoints = Number(player.PTS || 0) >= filters.minPoints;
        const matchesGames = Number(player.G || 0) >= filters.minGames;
        const age = Number(player.Age || 0);
        const matchesAge = age >= filters.minAge && age <= filters.maxAge;
        return matchesTerm && matchesPosition && matchesTeam && matchesPoints && matchesGames && matchesAge;
      }),
    [players, searchTerm, filters]
  );

  const leadersData = useMemo(() => {
    const sorted = [...filteredPlayers].sort((a, b) => {
      const key = leaderSort.key;
      const direction = leaderSort.direction === 'desc' ? -1 : 1;
      return (Number(a[key] || 0) - Number(b[key] || 0)) * direction;
    });
    return sorted.slice(0, leadersLimit);
  }, [filteredPlayers, leaderSort, leadersLimit]);

  const comparisonCandidates = useMemo(() => {
    return players.filter((player) =>
      player.Player.toLowerCase().includes(comparisonSearch.toLowerCase())
    );
  }, [players, comparisonSearch]);

  const comparisonStats = useMemo(() => {
    const selectedPlayers = comparisonPlayers
      .map((name) => players.find((p) => p.Player === name))
      .filter(Boolean);
    if (!selectedPlayers.length) return [];
    const statKeys = ['PTS', 'AST', 'TRB', 'FG%', '3P%', 'FT%'];
    const maxValues = statKeys.map(
      (key) => Math.max(...selectedPlayers.map((p) => Number(p[key] || 0)))
    );
    return statKeys.map((stat, idx) => ({
      label: stat,
      values: selectedPlayers.map((p) => Number(p[stat] || 0)),
      max: maxValues[idx]
    }));
  }, [comparisonPlayers, players]);

  const trendData = useMemo(() => {
    if (predictionResponse?.trend?.length) return predictionResponse.trend;
    if (!selected) return [];
    return createTrendData(Number(selected.PTS || 0));
  }, [selected, predictionResponse]);

  const handlePredict = async () => {
    try {
      const payload = {};
      payload.FG = Number(predictionInputs.FG) || 0;
      payload.TRB = Number(predictionInputs.REB) || 0;
      payload.AST = Number(predictionInputs.AST) || 0;
      payload.MP = Number(predictionInputs.MP) || 34;
      payload['USG%'] = Number(predictionInputs.USG) || 0.28;
      if (predictionTeam !== 'All') {
        payload.team = predictionTeam;
      }
      payload.model = selectedModel;
      if (vegasLine) payload.vegas_line = Number(vegasLine);
      if (opponentRank) payload.opponent_rank = Number(opponentRank);
      payload.rest_days = Number(restDays);
      const resp = await axios.post(`${API_BASE}/predict`, payload);
      setPredictionResult(resp.data);
      setPredictionResponse(resp.data);
    } catch (err) {
      console.error(err);
      setPredictionResult({ error: 'Prediction failed' });
    }
  };

  const toggleComparison = (name) => {
    setComparisonPlayers((prev) => {
      if (prev.includes(name)) return prev.filter((n) => n !== name);
      if (prev.length >= 4) return prev;
      return [...prev, name];
    });
  };

  const tableHeaders = [
    'Player',
    'PTS',
    'REB',
    'AST',
    'FG%',
    '3P%',
    'FT%',
    'eFG%',
    'TS%',
    'PER'
  ];

  const tableData = useMemo(
    () =>
      filteredPlayers.map((p) => ({
        Player: p.Player,
        PTS: formatStat(p.PTS),
        REB: formatStat(p.TRB ?? p.REB ?? 0),
        AST: formatStat(p.AST),
        'FG%': formatPercentage(p['FG%']),
        '3P%': formatPercentage(p['3P%']),
        'FT%': formatPercentage(p['FT%']),
        'eFG%': formatPercentage(p['eFG%']),
        'TS%': formatPercentage(p['TS%']),
        PER: formatStat(p.PER, 2)
      })),
    [filteredPlayers]
  );

  return (
    <div className="page">
      <header className="hero">
        <div>
          <p className="eyebrow">Real-Time NBA Analytics</p>
          <h1>{selected?.Player || 'Loading players...'}</h1>
          <p className="lead">
            {selected ? `${selected.Pos || 'N/A'} · ${selected.Tm || 'N/A'} · Age ${selected.Age || 'N/A'}` : ''}
          </p>
          <div className="hero-select">
            <select
              value={selected?.Player || ''}
              onChange={(e) => {
                const player = players.find((p) => p.Player === e.target.value);
                setSelected(player);
              }}
            >
              {players.map((player) => (
                <option key={player.Player} value={player.Player}>
                  {player.Player}
                </option>
              ))}
            </select>
          </div>
        </div>
        <div className="stat-grid">
          {heroStats.map((stat) => (
            <article key={stat.label} className="stat-box">
              <div className="stat-label">{stat.label}</div>
              <div className="stat-value">{stat.value}</div>
            </article>
          ))}
        </div>
      </header>

      <section className="panel search-panel">
        <div className="panel-header">
          <h2>Player Search & Filters</h2>
          <p>Search by name, team, or position with instant suggestions.</p>
        </div>
        <div className="search-row">
          <input
            placeholder="Search player, team, position..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
          {searchTerm && (
            <div className="suggestions">
              {filteredPlayers.slice(0, 6).map((player) => (
                <div
                  key={player.Player}
                  onClick={() => {
                    setSelected(player);
                    setSearchTerm('');
                  }}
                >
                  {player.Player} · {player.Tm} · {player.Pos}
                </div>
              ))}
            </div>
          )}
        </div>
        <div className="filters">
          <label>
            Position
            <select
              value={filters.position}
              onChange={(e) => setFilters((prev) => ({ ...prev, position: e.target.value }))}
            >
              {['All', 'PG', 'SG', 'SF', 'PF', 'C'].map((pos) => (
                <option key={pos} value={pos}>
                  {pos}
                </option>
              ))}
            </select>
          </label>
          <label>
            Team
            <select
              value={filters.team}
              onChange={(e) => setFilters((prev) => ({ ...prev, team: e.target.value }))}
            >
              <option value="All">All</option>
              {[...new Set(players.map((p) => p.Tm))].map((team) => (
                <option key={team} value={team}>
                  {team}
                </option>
              ))}
            </select>
          </label>
          <label>
            Min Points ({filters.minPoints})
            <input
              type="range"
              min="0"
              max="40"
              value={filters.minPoints}
              onChange={(e) => setFilters((prev) => ({ ...prev, minPoints: Number(e.target.value) }))}
            />
          </label>
          <label>
            Min Games ({filters.minGames})
            <input
              type="range"
              min="0"
              max="82"
              value={filters.minGames}
              onChange={(e) => setFilters((prev) => ({ ...prev, minGames: Number(e.target.value) }))}
            />
          </label>
          <label>
            Age Range ({filters.minAge}-{filters.maxAge})
            <div className="age-sliders">
              <input
                type="number"
                min="18"
                max="45"
                value={filters.minAge}
                onChange={(e) =>
                  setFilters((prev) => ({ ...prev, minAge: Number(e.target.value) || 18 }))
                }
              />
              <input
                type="number"
                min="18"
                max="45"
                value={filters.maxAge}
                onChange={(e) =>
                  setFilters((prev) => ({ ...prev, maxAge: Number(e.target.value) || 40 }))
                }
              />
            </div>
          </label>
        </div>
      </section>

      <section className="panel">
        <div className="panel-header">
          <h2>Sortable League Leaders</h2>
          <p>Sort by any stat, toggle list size, top 3 are highlighted.</p>
        </div>
        <div className="leader-controls">
          <div>
            <label>
              Sort by
              <select
                value={leaderSort.key}
                onChange={(e) => setLeaderSort((prev) => ({ ...prev, key: e.target.value }))}
              >
                {tableHeaders.slice(1).map((header) => (
                  <option key={header} value={header}>
                    {header}
                  </option>
                ))}
              </select>
            </label>
            <button
              onClick={() =>
                setLeaderSort((prev) => ({
                  ...prev,
                  direction: prev.direction === 'desc' ? 'asc' : 'desc'
                }))
              }
            >
              {leaderSort.direction === 'desc' ? 'Descending' : 'Ascending'}
            </button>
          </div>
          <div>
            {[10, 25, 50].map((value) => (
              <button
                key={value}
                className={leadersLimit === value ? 'active' : ''}
                onClick={() => setLeadersLimit(value)}
              >
                Top {value}
              </button>
            ))}
          </div>
        </div>
        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                {tableHeaders.map((header) => (
                  <th key={header}>{header}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {leadersData.map((row, idx) => (
                <tr key={row.Player}>
                  {tableHeaders.map((header) => (
                    <td key={header} className={idx < 3 ? 'highlight' : ''}>
                      {row[header]}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="panel">
        <div className="panel-header">
          <h2>Trend analysis</h2>
          <p>Last 10 games (simulated) with rolling averages.</p>
        </div>
        <div className="chart-wrapper">
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={trendData}>
              <CartesianGrid stroke="#374151" />
              <XAxis dataKey="name" stroke="#ccc" />
              <YAxis stroke="#ccc" />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="pts" stroke="#ff6b35" name="Game pts" />
              <Line type="monotone" dataKey="trend" stroke="#1d428a" name="Rolling avg" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </section>

      <section className="panel split">
        <div>
          <h2>Side-by-side comparison</h2>
          <div className="comparison-pickers">
            <input
              placeholder="Search for comparison players..."
              value={comparisonSearch}
              onChange={(e) => setComparisonSearch(e.target.value)}
            />
            <div className="comparison-suggestion-grid">
              {comparisonCandidates.slice(0, 15).map((player) => (
                <button
                  key={player.Player}
                  className={comparisonPlayers.includes(player.Player) ? 'selected' : ''}
                  onClick={() => toggleComparison(player.Player)}
                  disabled={
                    !comparisonPlayers.includes(player.Player) && comparisonPlayers.length >= 2
                  }
                >
                  {player.Player}
                </button>
              ))}
            </div>
          <p className="comparison-helper">
            Select up to 2 players from the suggestions to head-to-head. Clear one by clicking again.
          </p>
          </div>
          {comparisonPlayers.length !== 2 && (
            <p className="comparison-helper">
              Select exactly two players from the suggestions to enable comparison.
            </p>
          )}
          {comparisonPlayers.length === 2 && comparisonStats.length > 0 && (
            <div className="comparison-table multi">
              {comparisonStats.map((stat) => (
                <div key={stat.label} className="comparison-row-column">
                  <strong>{stat.label}</strong>
                  <div className="comparison-bars">
                    {stat.values.map((value, idx) => (
                      <div key={`${stat.label}-${idx}`} className="comparison-bar">
                        <span style={{ width: `${stat.max ? (value / stat.max) * 100 : 0}%` }} />
                        <small>{comparisonPlayers[idx]}</small>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
        <div>
          <h2>Prediction</h2>
          <div className="prediction-meta">
            <label>
              Team
              <select value={predictionTeam} onChange={(e) => setPredictionTeam(e.target.value)}>
                <option value="All">All</option>
                {[...new Set(players.map((p) => p.Tm))].map((team) => (
                  <option key={`team-${team}`} value={team}>
                    {team}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Model
              <select value={selectedModel} onChange={(e) => setSelectedModel(e.target.value)}>
                {models.map((model) => (
                  <option key={model} value={model}>
                    {model}
                  </option>
                ))}
              </select>
            </label>
          </div>
          <div className="prediction-grid">
            {['FG','REB','AST','MP'].map((key) => (
              <label key={key}>
                {key}
                <input
                  type="number"
                  value={predictionInputs[key]}
                  onChange={(e) =>
                    setPredictionInputs((prev) => ({ ...prev, [key]: e.target.value }))
                  }
                />
              </label>
            ))}
            <label>
              USG%
              <input
                type="number"
                step="0.01"
                value={predictionInputs.USG}
                onChange={(e) =>
                  setPredictionInputs((prev) => ({ ...prev, USG: e.target.value }))
                }
              />
            </label>
          </div>
          <button onClick={handlePredict}>Predict Points + Range</button>
          {predictionResult && (
            <div className="prediction-card">
              {predictionResult.error ? (
                <p>{predictionResult.error}</p>
              ) : (
                <p>
                  {predictionResult.prediction?.toFixed(1)} pts · Model:{' '}
                  {predictionResult.model_used || 'unknown'}
                </p>
              )}
            </div>
          )}
        </div>
      </section>

      {predictionResponse?.stat_line && (
        <section className="panel">
          <div className="panel-header">
            <h2>Full Stat Line + Confidence</h2>
            <p>Points, rebounds, assists, shooting splits plus model confidence.</p>
          </div>
          <div className="prediction-stat-line">
            {Object.entries(predictionResponse.stat_line).map(([key, data]) => (
              <div key={key} className="stat-line-entry">
                <strong>{key}</strong>
                <span>{data.value}</span>
              </div>
            ))}
          </div>
          {predictionResponse.confidence && (
            <div className="confidence-card">
              <span>Confidence: {predictionResponse.confidence.score}%</span>
              <small>{predictionResponse.confidence.label}</small>
              <ul>
                {predictionResponse.confidence.reasons.map((reason) => (
                  <li key={reason}>{reason}</li>
                ))}
              </ul>
            </div>
          )}
          {predictionResponse.over_under && (
            <div className="over-under-card">
              <strong>Over/Under ({predictionResponse.over_under.line})</strong>
              <p>
                Prediction {predictionResponse.over_under.prediction} ·{' '}
                {predictionResponse.over_under.recommendation}
              </p>
              <p>Probability: {predictionResponse.over_under.probability}% · Edge: {predictionResponse.over_under.edge}</p>
            </div>
          )}
        </section>
      )}

      {predictionResponse?.best_bets?.length > 0 && (
        <section className="panel">
          <div className="panel-header">
            <h2>Best Bet Scanner</h2>
            <p>Top prediction edges for the slate, filtered by confidence/edge.</p>
          </div>
          <div className="best-bets-grid">
            {predictionResponse.best_bets.map((bet) => (
              <div key={bet.player} className="best-bet-card">
                <strong>{bet.player}</strong>
                <p>
                  Model: {bet.model} · Confidence {bet.confidence}% · Edge {bet.edge}
                </p>
                <p>
                  Prediction {bet.prediction}, Line {bet.line}
                </p>
              </div>
            ))}
          </div>
        </section>
      )}

      {loading && <div className="loading">Loading players...</div>}
    </div>
  );
};

export default App;
