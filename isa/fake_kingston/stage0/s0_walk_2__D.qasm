OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $144;
barrier $142, $143, $144;
fin[0] = measure $142;
fin[1] = measure $143;
rec[0] = measure $144;
