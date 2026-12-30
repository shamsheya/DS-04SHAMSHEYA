import { render, screen } from '@testing-library/react';
import RouteSidebar from './components/RouteSidebar';

const route = {
  distance: '5.20', freeFlowTime: 15, trafficLength: '1.00',
  trafficTime: 22, delay: 7, aiPrediction: 21, selectedHour: 9,
};

test('shows live TomTom route data and the AI prediction', () => {
  render(<RouteSidebar data={route} onClose={() => {}} />);
  expect(screen.getByText('Live Traffic (TomTom)')).toBeInTheDocument();
  expect(screen.getByText('ETA at 9:00 AM')).toBeInTheDocument();
  expect(screen.getByText('21 min')).toBeInTheDocument();
});

test('never labels fallback data as live', () => {
  render(<RouteSidebar data={{ ...route, source: 'historical' }} onClose={() => {}} />);
  expect(screen.getByText('Historical Estimate (Not Live)')).toBeInTheDocument();
  expect(screen.queryByText('Live Traffic (TomTom)')).toBeNull();
});
