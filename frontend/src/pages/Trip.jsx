import { useParams } from "react-router-dom";

export default function Trip() {
  const { tripId } = useParams();
  return (
    <div style={{ padding: 24 }}>
      <h1>Trip</h1>
      <p>tripId: {tripId}</p>
    </div>
  );
}
