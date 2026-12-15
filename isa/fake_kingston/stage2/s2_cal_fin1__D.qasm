OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
x $142;
x $143;
barrier $142, $143;
fin[0] = measure $142;
fin[1] = measure $143;
