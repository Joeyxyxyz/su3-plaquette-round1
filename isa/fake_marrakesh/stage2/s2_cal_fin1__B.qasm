OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
x $98;
x $111;
barrier $98, $111;
fin[0] = measure $98;
fin[1] = measure $111;
