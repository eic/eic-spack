*     Stand-in for the FLUKA library: the entry points and common blocks
*     that BeAGLE links to, without any of the physics. A program that
*     is linked to this library runs with the FLUKA library in its place.
      SUBROUTINE FLSTUB(NAME)
      CHARACTER*(*) NAME
      WRITE(0,*) 'FLUKA is not available (stand-in for ', NAME, ').'
      WRITE(0,*) 'Use an installation of FLUKA: see the documentation.'
      STOP 1
      END

      SUBROUTINE FLMALC
      CALL FLSTUB('FLMALC')
      END

      SUBROUTINE NCDTRD
      CALL FLSTUB('NCDTRD')
      END

      SUBROUTINE INCINI
      CALL FLSTUB('INCINI')
      END

      SUBROUTINE EVEVAP
      CALL FLSTUB('EVEVAP')
      END

      SUBROUTINE EXPLOD
      CALL FLSTUB('EXPLOD')
      END

      SUBROUTINE RNINIT
      CALL FLSTUB('RNINIT')
      END

      DOUBLE PRECISION FUNCTION EXMSAZ()
      EXMSAZ = 0.0D0
      CALL FLSTUB('EXMSAZ')
      END

      DOUBLE PRECISION FUNCTION FLRNDM()
      FLRNDM = 0.0D0
      CALL FLSTUB('FLRNDM')
      END

      DOUBLE PRECISION FUNCTION AMNAMA()
      AMNAMA = 0.0D0
      CALL FLSTUB('AMNAMA')
      END

*     The common blocks that FLUKA sets with BLOCK DATA have to be data
*     of this library as well: a program then takes them from the library
*     it runs with, and does not get zeroed copies of its own.
      BLOCK DATA FLSTBD
      IMPLICIT DOUBLE PRECISION (A-H,O-Z)
      INCLUDE 'dimpar.inc'
      INCLUDE 'parevt.inc'
      INCLUDE 'evaflg.inc'
      INCLUDE 'frbkcm.inc'
      INCLUDE 'fheavy.inc'
      INCLUDE 'genstk.inc'
      INCLUDE 'resnuc.inc'
      DATA DPOWER /1.0D0/
      DATA FDSCST /1.0D0/
      DATA AMUFBK /1.0D0/
      DATA CXHEAV(1) /1.0D0/
      DATA ANHEAV(1) /'STUB'/
      END
