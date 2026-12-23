-- User code VHD file

-- The VT2848 The VT2848 General-Purpose Digital I/O Module has 48 channels,
-- each of which can be used as input or output. Each channel is connected using
-- one line (single-ended). The signals are referenced to the ECU ground, which is
-- connected to the VT2848 separately. A maximum voltage of 60 V is permissible
-- between the signal line and the ECU ground. Voltages are applied via two connections,
-- Vbatt (ECU power supply) and Vext (external power supply), which can be switched to
-- the module's outputs as needed.


library IEEE;
use IEEE.std_logic_1164.all;
use IEEE.NUMERIC_STD.all;
use IEEE.MATH_REAL.all;


ENTITY User IS
  GENERIC (
    -- @CMD=CONSTSSTART
    fpga_frequency : std_logic_vector(31 DOWNTO 0) := 32d"80000000"
    -- @CMD=CONSTSEND
    );
  PORT (
    --
    -- @CMD=SYSVARSTART
    PulseEnable_ch33 : in std_logic_vector(0 downto 0);
    PulsePeriod_ch33 : in std_logic_vector(31 downto 0);
    PulseWidth_ch33 : in std_logic_vector(31 downto 0);
    PulseRunning_ch33 : out std_logic_vector(0 downto 0) := (others => '0');
    -- @CMD=SYSVAREND
    --
    -- @CMD=TIMESTAMPSTART
    -- @CMD=TIMESTAMPEND
    --
    -- @CMD=IBCSTART
    in_ibc_1   : IN std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- in_ibc_1.wire
    in_ibc_2   : IN std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- in_ibc_2.wire
    in_ibc_3   : IN std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- in_ibc_3.wire
    in_ibc_4   : IN std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- in_ibc_4.wire

    out_ibc_1   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- out_ibc_1.wire
    out_ibc_2   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- out_ibc_2.wire
    out_ibc_3   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- out_ibc_3.wire
    out_ibc_4   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- out_ibc_4.wire
    -- @CMD=IBCEND
    --
    clk         : IN  std_logic;                                          -- Clock.clk
    areset      : IN  std_logic;                                          -- .reset
    h_areset    : IN  std_logic;
    --
    in_signal_1    : IN  std_logic_vector(0 DOWNTO 0);                    -- channel 1 digital input
    in_signal_2    : IN  std_logic_vector(0 DOWNTO 0);                    -- channel 2 digital input
    in_signal_3    : IN  std_logic_vector(0 DOWNTO 0);                    -- channel 3 digital input
    in_signal_4    : IN  std_logic_vector(0 DOWNTO 0);                    -- channel 4 digital input
    in_signal_5    : IN  std_logic_vector(0 DOWNTO 0);                    -- channel 5 digital input
    in_signal_6    : IN  std_logic_vector(0 DOWNTO 0);                    -- channel 6 digital input
    in_signal_7    : IN  std_logic_vector(0 DOWNTO 0);                    -- channel 7 digital input
    in_signal_8    : IN  std_logic_vector(0 DOWNTO 0);                    -- channel 8 digital input
    in_signal_9    : IN  std_logic_vector(0 DOWNTO 0);                    -- channel 9 digital input
    in_signal_10    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 10 digital input
    in_signal_11    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 11 digital input
    in_signal_12    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 12 digital input
    in_signal_13    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 13 digital input
    in_signal_14    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 14 digital input
    in_signal_15    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 15 digital input
    in_signal_16    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 16 digital input
    in_signal_17    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 17 digital input
    in_signal_18    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 18 digital input
    in_signal_19    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 19 digital input
    in_signal_20    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 20 digital input
    in_signal_21    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 21 digital input
    in_signal_22    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 22 digital input
    in_signal_23    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 23 digital input
    in_signal_24    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 24 digital input
    in_signal_25    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 25 digital input
    in_signal_26    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 26 digital input
    in_signal_27    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 27 digital input
    in_signal_28    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 28 digital input
    in_signal_29    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 29 digital input
    in_signal_30    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 30 digital input
    in_signal_31    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 31 digital input
    in_signal_32    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 32 digital input
    in_signal_33    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 33 digital input
    in_signal_34    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 34 digital input
    in_signal_35    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 35 digital input
    in_signal_36    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 36 digital input
    in_signal_37    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 37 digital input
    in_signal_38    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 38 digital input
    in_signal_39    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 39 digital input
    in_signal_40    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 40 digital input
    in_signal_41    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 41 digital input
    in_signal_42    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 42 digital input
    in_signal_43    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 43 digital input
    in_signal_44    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 44 digital input
    in_signal_45    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 45 digital input
    in_signal_46    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 46 digital input
    in_signal_47    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 47 digital input
    in_signal_48    : IN  std_logic_vector(0 DOWNTO 0);                   -- channel 48 digital input
    --
    out_signal_1   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- channel 1 digital output
    out_signal_2   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- channel 2 digital output
    out_signal_3   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- channel 3 digital output
    out_signal_4   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- channel 4 digital output
    out_signal_5   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- channel 5 digital output
    out_signal_6   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- channel 6 digital output
    out_signal_7   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- channel 7 digital output
    out_signal_8   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- channel 8 digital output
    out_signal_9   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0');  -- channel 9 digital output
    out_signal_10   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 10 digital output
    out_signal_11   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 11 digital output
    out_signal_12   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 12 digital output
    out_signal_13   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 13 digital output
    out_signal_14   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 14 digital output
    out_signal_15   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 15 digital output
    out_signal_16   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 16 digital output
    out_signal_17   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 17 digital output
    out_signal_18   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 18 digital output
    out_signal_19   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 19 digital output
    out_signal_20   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 20 digital output
    out_signal_21   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 21 digital output
    out_signal_22   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 22 digital output
    out_signal_23   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 23 digital output
    out_signal_24   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 24 digital output
    out_signal_25   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 25 digital output
    out_signal_26   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 26 digital output
    out_signal_27   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 27 digital output
    out_signal_28   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 28 digital output
    out_signal_29   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 29 digital output
    out_signal_30   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 30 digital output
    out_signal_31   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 31 digital output
    out_signal_32   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 32 digital output
    out_signal_33   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 33 digital output
    out_signal_34   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 34 digital output
    out_signal_35   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 35 digital output
    out_signal_36   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 36 digital output
    out_signal_37   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 37 digital output
    out_signal_38   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 38 digital output
    out_signal_39   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 39 digital output
    out_signal_40   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 40 digital output
    out_signal_41   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 41 digital output
    out_signal_42   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 42 digital output
    out_signal_43   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 43 digital output
    out_signal_44   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 44 digital output
    out_signal_45   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 45 digital output
    out_signal_46   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 46 digital output
    out_signal_47   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 47 digital output
    out_signal_48   : OUT std_logic_vector(0 DOWNTO 0) := (OTHERS => '0'); -- channel 48 digital output
    --
    in_invar_update : IN  std_logic;                                       -- invar update notification
    in_timestamp    : IN  std_logic_vector(63 DOWNTO 0);                   -- current module time
    --
    debug_LED_1 : OUT std_logic_vector(0 DOWNTO 0)  := (OTHERS => '0');    -- debug LED 1
    debug_LED_2 : OUT std_logic_vector(0 DOWNTO 0)  := (OTHERS => '0');    -- debug LED 2
    debug_LED_3 : OUT std_logic_vector(0 DOWNTO 0)  := (OTHERS => '0');    -- debug LED 3
    debug_LED_4 : OUT std_logic_vector(0 DOWNTO 0)  := (OTHERS => '0');    -- debug LED 4
    debug_LED_5 : OUT std_logic_vector(0 DOWNTO 0)  := (OTHERS => '0')     -- debug LED 5
    );
END;

ARCHITECTURE rtl OF User IS

  -- @CMD=MODELRECORDSTART
  -- @CMD=MODELRECORDEND

  -- Pulse generator: one tick = 12.5 ns at 80 MHz
  SIGNAL cnt     : unsigned(31 DOWNTO 0) := (OTHERS => '0');
  SIGNAL pulse_o : std_logic := '0';
  SIGNAL running : std_logic := '0';

BEGIN

  -- @CMD=MODELMAPSTART
  -- @CMD=MODELMAPEND

  gen : PROCESS (clk, areset)
    VARIABLE period : unsigned(31 DOWNTO 0);
    VARIABLE width  : unsigned(31 DOWNTO 0);
  BEGIN
    IF (areset = '1') THEN
      cnt     <= (OTHERS => '0');
      pulse_o <= '0';
      running <= '0';
    ELSIF rising_edge(clk) THEN
      period := unsigned(PulsePeriod_ch33);
      width  := unsigned(PulseWidth_ch33);
      IF PulseEnable_ch33(0) = '1' AND period /= 0 THEN
        running <= '1';
        -- restart the period when the counter reaches the end or period was shortened
        IF cnt + 1 >= period THEN
          cnt <= (OTHERS => '0');
        ELSE
          cnt <= cnt + 1;
        END IF;
        IF cnt < width THEN
          pulse_o <= '1';
        ELSE
          pulse_o <= '0';
        END IF;
      ELSE
        running <= '0';
        cnt     <= (OTHERS => '0');
        pulse_o <= '0';
      END IF;
    END IF;
  END PROCESS gen;

  out_signal_33(0)     <= pulse_o;
  PulseRunning_ch33(0) <= running;
  debug_LED_1(0)       <= running;

END ARCHITECTURE rtl;  -- of  User
