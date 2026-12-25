*     Declarations with the layout of the FLUKA 4-5.2 include file of
*     the same name, to compile code that calls FLUKA where FLUKA is not
*     installed. Not part of FLUKA (https://fluka.cern, CERN and INFN).
      PARAMETER ( MXHEAV = 120 )
      CHARACTER*8 ANHEAV
      COMMON / FHEAVY / CXHEAV (MXHEAV), CYHEAV (MXHEAV),
     &                  CZHEAV (MXHEAV), TKHEAV (MXHEAV),
     &                  PHEAVY (MXHEAV), WHEAVY (MXHEAV),
     &                  AGHEAV (MXHEAV), BHHEAV (IHYPMX,KXHEAV),
     &                  AMHEAV (KXHEAV), AMNHEA (KXHEAV),
     &                  KHEAVY (MXHEAV), INFHEA (MXHEAV),
     &                  ICHEAV (KXHEAV), IBHEAV (KXHEAV),
     &                  IMHEAV (KXHEAV), IHHEAV (KXHEAV),
     &                  KHHEAV (IHYPMX,KXHEAV), NPHEAV
      COMMON / FHEAVC / ANHEAV (KXHEAV)
      SAVE / FHEAVY /, / FHEAVC /
