OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
x $46;
x $47;
barrier $47, $46;
fin[0] = measure $47;
fin[1] = measure $46;
