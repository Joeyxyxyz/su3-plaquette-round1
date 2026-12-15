OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $95, $94;
fin[0] = measure $95;
fin[1] = measure $94;
