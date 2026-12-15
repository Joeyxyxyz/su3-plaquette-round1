OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
x $151;
x $152;
barrier $152, $151;
fin[0] = measure $152;
fin[1] = measure $151;
