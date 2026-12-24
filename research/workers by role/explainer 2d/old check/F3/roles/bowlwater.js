function draw(g, t) {
  const P = S.geo.bowl;
  const top = Math.min(...P.map(p => p[1]));
  const bottom = Math.max(...P.map(p => p[1]));
  const k = Math.max(0, Math.min(1, S.bowlK(t)));
  const s = bottom + 14 - k * (bottom - top + 28);
  const crossAt = (A, B) => [A[0] + (B[0] - A[0]) * (s - A[1]) / (B[1] - A[1]), s];
  const out = [];
  for (let i = 0; i < P.length; i++) {
    const A = P[(i + P.length - 1) % P.length];
    const B = P[i];
    const inA = A[1] >= s, inB = B[1] >= s;
    if (inB) {
      if (!inA) out.push(crossAt(A, B));
      out.push(B);
    } else if (inA) {
      out.push(crossAt(A, B));
    }
  }
  g.at({ id: "bowlwater" }, g => {
    if (out.length >= 3) g.shape(out, { fill: S.col.water, line: 0 });
  });
}
