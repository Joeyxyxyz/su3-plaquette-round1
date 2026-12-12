OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
x $105;
x $117;
barrier $117, $105;
fin[0] = measure $117;
fin[1] = measure $105;
