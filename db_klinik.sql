-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: localhost
-- Generation Time: Nov 12, 2026 at 07:32 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `db_klinik`
--

-- --------------------------------------------------------

--
-- Table structure for table `detail_transaksi`
--

CREATE TABLE `detail_transaksi` (
  `no_nota` int(11) NOT NULL,
  `id_tindakan` varchar(10) NOT NULL,
  `jumlah` int(11) DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `detail_transaksi`
--

INSERT INTO `detail_transaksi` (`no_nota`, `id_tindakan`, `jumlah`) VALUES
(1, 'T-001', 1),
(1, 'T-003', 1),
(2, 'T-001', 1);

-- --------------------------------------------------------

--
-- Table structure for table `pasien`
--

CREATE TABLE `pasien` (
  `id_pasien` varchar(10) NOT NULL,
  `nama_pasien` varchar(50) NOT NULL,
  `jenis_pasien` enum('Pasien Umum','Pasien BPJS','Pasien Asuransi') NOT NULL,
  `no_bpjs` varchar(6) DEFAULT NULL,
  `no_polis` varchar(25) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `pasien`
--

INSERT INTO `pasien` (`id_pasien`, `nama_pasien`, `jenis_pasien`, `no_bpjs`, `no_polis`) VALUES
('P-001', 'Samudra Wijaya', 'Pasien BPJS', '001122', NULL),
('P-002', 'Akhmad Alwan', 'Pasien BPJS', '002233', NULL),
('P-003', 'Muhammad Izul', 'Pasien Asuransi', NULL, '221100'),
('P-004', 'Nancy Zahro', 'Pasien Asuransi', NULL, '332200'),
('P-005', 'Budi Henandra', 'Pasien Umum', 'NULL', NULL),
('P-006', 'Sultan Hafiz', 'Pasien Umum', NULL, NULL),
('P-007', 'Fernando Wijaya', 'Pasien Umum', NULL, NULL);

-- --------------------------------------------------------

--
-- Table structure for table `rekam_medis`
--

CREATE TABLE `rekam_medis` (
  `id_pasien` varchar(10) NOT NULL,
  `golongan_darah` varchar(3) DEFAULT NULL,
  `riwayat_alergi` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `rekam_medis`
--

INSERT INTO `rekam_medis` (`id_pasien`, `golongan_darah`, `riwayat_alergi`) VALUES
('P-001', 'O', 'Alergi Ikan'),
('P-002', 'A', 'Tidak Ada'),
('P-003', 'B', 'Alergi Bulu'),
('P-004', 'A', 'Tidak Ada');

-- --------------------------------------------------------

--
-- Table structure for table `tindakan`
--

CREATE TABLE `tindakan` (
  `id_tindakan` varchar(10) NOT NULL,
  `nama_tindakan` varchar(50) NOT NULL,
  `biaya` decimal(12,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `tindakan`
--

INSERT INTO `tindakan` (`id_tindakan`, `nama_tindakan`, `biaya`) VALUES
('T-001', 'Konsultasi & Pemeriksaan Umum', 50000.00),
('T-002', 'Pembersihan & Jahit Luka', 100000.00),
('T-003', 'Cek Gula Darah & Kolesterol', 40000.00),
('T-004', 'Cek Kondisi Lambung', 65000.00);

-- --------------------------------------------------------

--
-- Table structure for table `transaksi`
--

CREATE TABLE `transaksi` (
  `no_nota` int(11) NOT NULL,
  `id_pasien` varchar(10) NOT NULL,
  `biaya_tindakan` decimal(12,2) NOT NULL,
  `biaya_obat` decimal(12,2) NOT NULL,
  `total_bayar` decimal(12,2) NOT NULL,
  `tgl_transaksi` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `transaksi`
--

INSERT INTO `transaksi` (`no_nota`, `id_pasien`, `biaya_tindakan`, `biaya_obat`, `total_bayar`, `tgl_transaksi`) VALUES
(1, 'P-001', 200000.00, 120000.00, 200000.00, '2026-11-02 09:06:23'),
(2, 'P-001', 58000.00, 15000.00, 58000.00, '2026-11-02 10:01:10'),
(3, 'P-003', 120000.00, 50000.00, 136000.00, '2026-11-02 10:12:21'),
(4, 'P-005', 120000.00, 10000.00, 130000.00, '2026-11-06 14:30:01'),
(6, 'P-006', 200000.00, 50000.00, 250000.00, '2026-11-06 14:47:14'),
(7, 'P-007', 120000.00, 30000.00, 150000.00, '2026-11-10 07:19:14'),
(8, 'P-003', 150000.00, 50000.00, 160000.00, '2026-11-10 07:20:34'),
(9, 'P-002', 0.00, 0.00, 0.00, '2026-11-12 01:34:43');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `detail_transaksi`
--
ALTER TABLE `detail_transaksi`
  ADD PRIMARY KEY (`no_nota`,`id_tindakan`),
  ADD KEY `id_tindakan` (`id_tindakan`);

--
-- Indexes for table `pasien`
--
ALTER TABLE `pasien`
  ADD PRIMARY KEY (`id_pasien`);

--
-- Indexes for table `rekam_medis`
--
ALTER TABLE `rekam_medis`
  ADD PRIMARY KEY (`id_pasien`);

--
-- Indexes for table `tindakan`
--
ALTER TABLE `tindakan`
  ADD PRIMARY KEY (`id_tindakan`);

--
-- Indexes for table `transaksi`
--
ALTER TABLE `transaksi`
  ADD PRIMARY KEY (`no_nota`),
  ADD KEY `id_pasien` (`id_pasien`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `transaksi`
--
ALTER TABLE `transaksi`
  MODIFY `no_nota` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=10;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `detail_transaksi`
--
ALTER TABLE `detail_transaksi`
  ADD CONSTRAINT `detail_transaksi_ibfk_1` FOREIGN KEY (`no_nota`) REFERENCES `transaksi` (`no_nota`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `detail_transaksi_ibfk_2` FOREIGN KEY (`id_tindakan`) REFERENCES `tindakan` (`id_tindakan`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `rekam_medis`
--
ALTER TABLE `rekam_medis`
  ADD CONSTRAINT `rekam_medis_ibfk_1` FOREIGN KEY (`id_pasien`) REFERENCES `pasien` (`id_pasien`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `transaksi`
--
ALTER TABLE `transaksi`
  ADD CONSTRAINT `transaksi_ibfk_1` FOREIGN KEY (`id_pasien`) REFERENCES `pasien` (`id_pasien`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
