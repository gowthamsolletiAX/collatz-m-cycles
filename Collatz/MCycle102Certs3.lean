import Collatz.MCycle102Shapes

namespace Collatz

/-- Certificates for shape chunk 3 of 7 (`m = 102`). -/
theorem certs102_3 : certsOK 102 20 grid102 data102.certs shapes102_3 = true := by
  decide +kernel

end Collatz
