import java.util.ArrayList;
import java.util.List;

public class C02 {
    interface Registro {
        String apresentar(String protocolo, int quantidade);
    }

    static final class RegistroLocal implements Registro {
        private final String guiche;

        RegistroLocal(String guiche) {
            this.guiche = guiche;
        }

        public String apresentar(String protocolo, int quantidade) {
            return "Guiche " + guiche + ": " + protocolo + " / " + quantidade;
        }
    }

    static final class RegistroExterno implements Registro {
        private final String destino;

        RegistroExterno(String destino) {
            this.destino = destino;
        }

        public String apresentar(String protocolo, int quantidade) {
            return "Destino " + destino + ": " + protocolo + " / " + quantidade;
        }
    }

    static abstract class Unidade {
        private final List<String> processados = new ArrayList<>();

        public final String processar(String protocolo, int quantidade) {
            if (protocolo == null || protocolo.isBlank() || quantidade <= 0) {
                throw new IllegalArgumentException("Dados invalidos");
            }
            if (processados.contains(protocolo)) {
                throw new IllegalStateException("Protocolo ja processado");
            }
            Registro registro;
            if (this instanceof UnidadeLocal) {
                UnidadeLocal local = (UnidadeLocal) this;
                registro = new RegistroLocal(local.guiche);
            } else if (this instanceof UnidadeExterna) {
                UnidadeExterna externa = (UnidadeExterna) this;
                registro = new RegistroExterno(externa.destino);
            } else {
                throw new IllegalStateException("Unidade nao suportada");
            }
            String comprovante = registro.apresentar(protocolo, quantidade);
            processados.add(protocolo);
            return comprovante;
        }

        public final int totalProcessados() {
            return processados.size();
        }
    }

    static final class UnidadeLocal extends Unidade {
        final String guiche;

        UnidadeLocal(String guiche) {
            this.guiche = guiche;
        }
    }

    static final class UnidadeExterna extends Unidade {
        final String destino;

        UnidadeExterna(String destino) {
            this.destino = destino;
        }
    }

    public static void main(String[] args) {
        List<Unidade> unidades = List.of(
                new UnidadeLocal("A3"), new UnidadeExterna("Fortaleza"));
        for (Unidade unidade : unidades) {
            System.out.println(unidade.processar("REQ-01", 4));
            System.out.println("Processados: " + unidade.totalProcessados());
        }
    }
}
