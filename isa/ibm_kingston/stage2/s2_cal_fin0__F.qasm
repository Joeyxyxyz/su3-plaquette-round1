OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $71, $70;
fin[0] = measure $71;
fin[1] = measure $70;
