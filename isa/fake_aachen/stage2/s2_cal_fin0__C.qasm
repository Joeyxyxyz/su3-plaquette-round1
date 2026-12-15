OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $28, $27;
fin[0] = measure $28;
fin[1] = measure $27;
