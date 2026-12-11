import React, {Component, Suspense, lazy} from 'react';
const Charts = lazy(() => import('./Charts.jsx'));

class ChartBoundary extends Component {
  state = {failed:false};
  static getDerivedStateFromError() { return {failed:true}; }
  render() {
    return this.state.failed ? <p role="status">Chưa tải được biểu đồ. Bạn vẫn có thể xem bảng số liệu bên dưới; tải lại trang để thử lại.</p> : this.props.children;
  }
}

export default function ChartPanel(props) {
  return <ChartBoundary><Suspense fallback={<p role="status">Đang tải biểu đồ…</p>}><Charts {...props}/></Suspense></ChartBoundary>;
}
