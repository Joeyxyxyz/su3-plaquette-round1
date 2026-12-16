OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $71;
barrier $71, $70, $69;
fin[0] = measure $71;
fin[1] = measure $70;
rec[0] = measure $69;
