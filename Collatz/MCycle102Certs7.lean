import Collatz.MCycle102Shapes

namespace Collatz

/-- Certificates for shape chunk 7 of 7 (`m = 102`). -/
theorem certs102_7 : certsOK 102 20 grid102 data102.certs shapes102_7 = true := by
  decide +kernel

end Collatz
